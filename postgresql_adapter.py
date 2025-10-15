"""
PostgreSQL数据库适配器
实现PostgreSQL数据库的连接和查询功能

Copyright (c) 2025 qyue
Licensed under the MIT License.
See LICENSE file in the project root for full license information.
"""
import psycopg2
import psycopg2.extras
from typing import List, Dict, Any, Optional
from contextlib import contextmanager
from decimal import Decimal
import logging
import time

from database_adapter import DatabaseAdapter
from config import get_config_instance, SecurityMode

logger = logging.getLogger(__name__)


class QueryCache:
    """查询缓存管理器"""
    
    def __init__(self, max_size: int = 100, ttl: int = 300):
        """
        初始化查询缓存
        
        Args:
            max_size: 最大缓存条目数
            ttl: 缓存生存时间（秒）
        """
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.max_size = max_size
        self.ttl = ttl
        self.access_times: Dict[str, float] = {}
    
    def _generate_key(self, sql: str, schema: str = None) -> str:
        """生成缓存键"""
        import hashlib
        key_data = f"{sql}_{schema or ''}"
        return hashlib.md5(key_data.encode('utf-8')).hexdigest()
    
    def get(self, sql: str, schema: str = None) -> Optional[List[Dict[str, Any]]]:
        """获取缓存结果"""
        key = self._generate_key(sql, schema)
        
        if key not in self.cache:
            return None
        
        # 检查是否过期
        if time.time() - self.cache[key]['timestamp'] > self.ttl:
            self._remove(key)
            return None
        
        # 更新访问时间
        self.access_times[key] = time.time()
        logger.debug(f"缓存命中: {sql[:50]}...")
        return self.cache[key]['data']
    
    def set(self, sql: str, data: List[Dict[str, Any]], schema: str = None):
        """设置缓存结果"""
        key = self._generate_key(sql, schema)
        
        # 如果缓存已满，删除最旧的条目
        if len(self.cache) >= self.max_size:
            self._evict_oldest()
        
        self.cache[key] = {
            'data': data,
            'timestamp': time.time(),
            'sql': sql,
            'schema': schema
        }
        self.access_times[key] = time.time()
        logger.debug(f"缓存设置: {sql[:50]}...")
    
    def _remove(self, key: str):
        """删除缓存条目"""
        if key in self.cache:
            del self.cache[key]
        if key in self.access_times:
            del self.access_times[key]
    
    def _evict_oldest(self):
        """删除最旧的缓存条目"""
        if not self.access_times:
            return
        
        oldest_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
        self._remove(oldest_key)
    
    def clear(self):
        """清空缓存"""
        self.cache.clear()
        self.access_times.clear()
        logger.info("查询缓存已清空")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        return {
            'cache_size': len(self.cache),
            'max_size': self.max_size,
            'ttl': self.ttl,
            'entries': list(self.cache.keys())
        }


class SQLValidator:
    """SQL语句验证器"""
    
    # 只读操作
    READONLY_OPERATIONS = {
        'SELECT', 'WITH', 'SHOW', 'DESCRIBE', 'EXPLAIN', 'ANALYZE'
    }
    
    # 写入操作
    WRITE_OPERATIONS = {
        'INSERT', 'UPDATE'
    }
    
    # 危险操作
    DANGEROUS_OPERATIONS = {
        'DELETE', 'DROP', 'CREATE', 'ALTER', 'TRUNCATE', 'GRANT', 'REVOKE'
    }
    
    @classmethod
    def validate_sql(cls, sql: str, security_mode: SecurityMode) -> bool:
        """验证SQL语句是否符合当前安全模式"""
        sql_upper = sql.upper().strip()
        
        # 提取SQL的第一个关键字
        first_keyword = cls._extract_first_keyword(sql_upper)
        
        if security_mode == SecurityMode.READONLY:
            return cls._validate_readonly(first_keyword, sql_upper)
        elif security_mode == SecurityMode.LIMITED_WRITE:
            return cls._validate_limited_write(first_keyword, sql_upper)
        elif security_mode == SecurityMode.FULL_ACCESS:
            return True  # 完全访问模式允许所有操作
        
        return False
    
    @classmethod
    def _extract_first_keyword(cls, sql_upper: str) -> str:
        """提取SQL的第一个关键字"""
        words = sql_upper.split()
        return words[0] if words else ""
    
    @classmethod
    def _validate_readonly(cls, first_keyword: str, sql_upper: str) -> bool:
        """验证只读模式的SQL"""
        if first_keyword not in cls.READONLY_OPERATIONS:
            return False
        
        # 对于SELECT查询，进行更精确的检查
        if first_keyword == 'SELECT':
            import re
            dangerous_patterns = [
                r'\bDROP\s+TABLE\b',
                r'\bTRUNCATE\s+TABLE\b', 
                r'\bDELETE\s+FROM\b',
                r'\bINSERT\s+INTO\b',
                r'\bUPDATE\s+\w+\s+SET\b',
                r'\bCREATE\s+TABLE\b',
                r'\bALTER\s+TABLE\b'
            ]
            
            for pattern in dangerous_patterns:
                if re.search(pattern, sql_upper):
                    return False
        else:
            forbidden_in_readonly = cls.WRITE_OPERATIONS.union(cls.DANGEROUS_OPERATIONS)
            for forbidden in forbidden_in_readonly:
                if forbidden in sql_upper:
                    return False
        
        return True
    
    @classmethod
    def _validate_limited_write(cls, first_keyword: str, sql_upper: str) -> bool:
        """验证限制写入模式的SQL"""
        allowed_operations = cls.READONLY_OPERATIONS.union(cls.WRITE_OPERATIONS)
        
        if first_keyword not in allowed_operations:
            return False
        
        # 检查是否包含危险操作
        for dangerous in cls.DANGEROUS_OPERATIONS:
            if dangerous in sql_upper:
                return False
        
        return True
    
    @classmethod
    def get_error_message(cls, sql: str, security_mode: SecurityMode) -> str:
        """获取具体的错误信息"""
        sql_upper = sql.upper().strip()
        first_keyword = cls._extract_first_keyword(sql_upper)
        
        if security_mode == SecurityMode.READONLY:
            if first_keyword in cls.WRITE_OPERATIONS:
                return f"只读模式下禁止写入操作: {first_keyword}"
            elif first_keyword in cls.DANGEROUS_OPERATIONS:
                return f"只读模式下禁止危险操作: {first_keyword}"
            else:
                return f"只读模式下不支持的操作: {first_keyword}"
        
        elif security_mode == SecurityMode.LIMITED_WRITE:
            if first_keyword in cls.DANGEROUS_OPERATIONS:
                return f"限制写入模式下禁止危险操作: {first_keyword}"
            else:
                return f"限制写入模式下不支持的操作: {first_keyword}"
        
        return "操作被安全策略禁止"


class PostgreSQLAdapter(DatabaseAdapter):
    """PostgreSQL数据库适配器"""
    
    DEFAULT_SCHEMA = 'public'
    
    def __init__(self):
        self.config = get_config_instance()
        self.sql_validator = SQLValidator()
        # 初始化查询缓存
        self.query_cache = QueryCache(
            max_size=getattr(self.config, 'cache_max_size', 100),
            ttl=getattr(self.config, 'cache_ttl', 300)
        )
        logger.info(f"PostgreSQL数据库服务初始化完成，安全模式: {self.config.security_mode.value}")
    
    @contextmanager
    def get_connection(self):
        """获取PostgreSQL数据库连接上下文管理器"""
        conn = None
        try:
            conn = psycopg2.connect(
                host=self.config.host,
                port=self.config.port,
                user=self.config.username,
                password=self.config.password,
                database=self.config.database,
                connect_timeout=self.config.connect_timeout
            )
            
            # 设置只读模式
            if self.config.is_readonly_mode():
                conn.set_session(readonly=True)
                logger.info("已设置PostgreSQL连接为只读模式")
            
            logger.info(f"成功连接到PostgreSQL数据库（{self.config.security_mode.value}模式）")
            yield conn
            
        except psycopg2.Error as e:
            logger.error(f"PostgreSQL数据库连接错误: {e}")
            raise
        finally:
            if conn:
                conn.close()
                logger.info("PostgreSQL数据库连接已关闭")
    
    def execute_query(self, sql: str, params: Optional[tuple] = None, use_cache: bool = True) -> List[Dict[str, Any]]:
        """执行查询语句"""
        # 安全检查：验证SQL是否符合当前安全模式
        if not self.sql_validator.validate_sql(sql, self.config.security_mode):
            error_msg = self.sql_validator.get_error_message(sql, self.config.security_mode)
            raise ValueError(f"SQL操作被安全策略禁止: {error_msg}")
        
        # 对于只读查询，尝试从缓存获取
        if use_cache and sql.upper().strip().startswith(('SELECT', 'WITH', 'SHOW', 'EXPLAIN')):
            cached_result = self.query_cache.get(sql)
            if cached_result is not None:
                logger.debug(f"从缓存返回查询结果: {sql[:50]}...")
                return cached_result
        
        # 记录查询日志（如果启用）
        if self.config.enable_query_log:
            logger.info(f"执行SQL ({self.config.security_mode.value}): {sql[:200]}...")
        
        with self.get_connection() as conn:
            with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
                try:
                    cur.execute(sql, params)
                    
                    # 对于查询操作，获取结果
                    if sql.upper().strip().startswith(('SELECT', 'WITH', 'SHOW', 'EXPLAIN')):
                        results = cur.fetchall()
                        
                        # 将结果转换为普通字典列表
                        result_dicts = [dict(row) for row in results]
                        
                        # 处理Decimal类型
                        def convert_decimals(obj):
                            if isinstance(obj, dict):
                                return {k: convert_decimals(v) for k, v in obj.items()}
                            elif isinstance(obj, list):
                                return [convert_decimals(item) for item in obj]
                            elif isinstance(obj, Decimal):
                                return float(obj)
                            else:
                                return obj
                        
                        result_dicts = convert_decimals(result_dicts)
                        
                        # 限制返回结果数量
                        if len(result_dicts) > self.config.max_result_rows:
                            logger.warning(f"查询结果超过限制({self.config.max_result_rows})，截断返回")
                            result_dicts = result_dicts[:self.config.max_result_rows]
                        
                        logger.info(f"查询执行成功，返回 {len(result_dicts)} 条记录")
                        
                        # 将查询结果缓存
                        if use_cache:
                            self.query_cache.set(sql, result_dicts)
                        
                        return result_dicts
                    else:
                        # 对于非查询操作，提交并返回影响的行数
                        conn.commit()
                        affected_rows = cur.rowcount
                        logger.info(f"操作执行成功，影响 {affected_rows} 行")
                        return [{"affected_rows": affected_rows, "status": "success"}]
                        
                except psycopg2.Error as e:
                    conn.rollback()
                    logger.error(f"SQL执行失败: {e}")
                    raise
    
    def execute_safe_query(self, sql: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """执行安全查询（强制只读）"""
        # 强制验证为只读操作
        if not self.sql_validator.validate_sql(sql, SecurityMode.READONLY):
            raise ValueError("系统查询必须是只读操作")
        
        return self.execute_query(sql, params)
    
    def get_all_tables(self, schema: str = None) -> List[Dict[str, Any]]:
        """获取所有表信息"""
        if schema is None:
            schema = self.DEFAULT_SCHEMA
            
        # 验证模式是否在允许列表中
        if not self._is_schema_allowed(schema):
            allowed_schemas = self._get_allowed_schemas_display()
            raise ValueError(f"不允许访问模式: {schema}，允许的模式: {allowed_schemas}")
        
        # PostgreSQL查询表信息的SQL
        sql = """
        SELECT 
            schemaname,
            tablename,
            tableowner,
            hasindexes,
            hasrules,
            hastriggers,
            rowsecurity
        FROM pg_catalog.pg_tables 
        WHERE schemaname = %s
        ORDER BY tablename
        """
        return self.execute_safe_query(sql, (schema,))
    
    def get_available_schemas(self) -> List[Dict[str, Any]]:
        """获取用户有权限访问的所有schema"""
        sql = """
        SELECT 
            schema_name as schemaname
        FROM information_schema.schemata
        WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'pg_toast')
        ORDER BY schema_name
        """
        return self.execute_safe_query(sql)
    
    def get_table_structure(self, table_name: str, schema: str = None) -> List[Dict[str, Any]]:
        """获取表结构信息"""
        if schema is None:
            schema = self.DEFAULT_SCHEMA
            
        # 验证模式是否在允许列表中
        if not self._is_schema_allowed(schema):
            allowed_schemas = self._get_allowed_schemas_display()
            raise ValueError(f"不允许访问模式: {schema}，允许的模式: {allowed_schemas}")
        
        # PostgreSQL查询表结构的SQL
        sql = """
        SELECT 
            c.column_name,
            c.data_type,
            c.character_maximum_length,
            c.numeric_precision,
            c.numeric_scale,
            c.is_nullable,
            c.column_default,
            c.ordinal_position,
            CASE 
                WHEN pk.column_name IS NOT NULL THEN 'YES'
                ELSE 'NO'
            END as is_primary_key,
            pgd.description as column_comment
        FROM information_schema.columns c
        LEFT JOIN pg_catalog.pg_statio_all_tables st 
            ON c.table_schema = st.schemaname 
            AND c.table_name = st.relname
        LEFT JOIN pg_catalog.pg_description pgd 
            ON pgd.objoid = st.relid 
            AND pgd.objsubid = c.ordinal_position
        LEFT JOIN (
            SELECT ku.column_name
            FROM information_schema.table_constraints tc
            JOIN information_schema.key_column_usage ku
                ON tc.constraint_name = ku.constraint_name
                AND tc.table_schema = ku.table_schema
            WHERE tc.constraint_type = 'PRIMARY KEY'
                AND tc.table_schema = %s
                AND tc.table_name = %s
        ) pk ON c.column_name = pk.column_name
        WHERE c.table_schema = %s
            AND c.table_name = %s
        ORDER BY c.ordinal_position
        """
        return self.execute_safe_query(sql, (schema, table_name, schema, table_name))
    
    def get_table_comment(self, table_name: str, schema: str = None) -> str:
        """获取表的注释"""
        if schema is None:
            schema = self.DEFAULT_SCHEMA
            
        if not self._is_schema_allowed(schema):
            allowed_schemas = self._get_allowed_schemas_display()
            raise ValueError(f"不允许访问模式: {schema}，允许的模式: {allowed_schemas}")
        
        try:
            sql = """
            SELECT obj_description((quote_ident(%s) || '.' || quote_ident(%s))::regclass) as comment
            """
            result = self.execute_safe_query(sql, (schema, table_name))
            if result and result[0].get('comment'):
                return result[0].get('comment')
            return ""
        except Exception:
            return ""
    
    def get_table_indexes(self, table_name: str, schema: str = None) -> List[Dict[str, Any]]:
        """获取表索引信息"""
        if schema is None:
            schema = self.DEFAULT_SCHEMA
            
        if not self._is_schema_allowed(schema):
            allowed_schemas = self._get_allowed_schemas_display()
            raise ValueError(f"不允许访问模式: {schema}，允许的模式: {allowed_schemas}")
        
        try:
            sql = """
            SELECT
                i.relname as indexname,
                pg_get_indexdef(i.oid) as indexdef,
                CASE WHEN ix.indisunique THEN 'YES' ELSE 'NO' END as is_unique
            FROM pg_catalog.pg_class t
            JOIN pg_catalog.pg_index ix ON t.oid = ix.indrelid
            JOIN pg_catalog.pg_class i ON i.oid = ix.indexrelid
            JOIN pg_catalog.pg_namespace n ON n.oid = t.relnamespace
            WHERE n.nspname = %s
                AND t.relname = %s
            ORDER BY i.relname
            """
            return self.execute_safe_query(sql, (schema, table_name))
        except Exception as e:
            logger.warning(f"获取索引信息失败: {e}")
            return []
    
    def get_table_constraints(self, table_name: str, schema: str = None) -> List[Dict[str, Any]]:
        """获取表约束信息"""
        if schema is None:
            schema = self.DEFAULT_SCHEMA
            
        if not self._is_schema_allowed(schema):
            allowed_schemas = self._get_allowed_schemas_display()
            raise ValueError(f"不允许访问模式: {schema}，允许的模式: {allowed_schemas}")
        
        try:
            sql = """
            SELECT
                tc.constraint_name,
                tc.constraint_type,
                kcu.column_name,
                CASE 
                    WHEN tc.constraint_type = 'FOREIGN KEY' THEN
                        ccu.table_schema || '.' || ccu.table_name || '.' || ccu.column_name
                    ELSE NULL
                END as foreign_key_references
            FROM information_schema.table_constraints tc
            LEFT JOIN information_schema.key_column_usage kcu
                ON tc.constraint_name = kcu.constraint_name
                AND tc.table_schema = kcu.table_schema
            LEFT JOIN information_schema.constraint_column_usage ccu
                ON tc.constraint_name = ccu.constraint_name
                AND tc.table_schema = ccu.table_schema
            WHERE tc.table_schema = %s
                AND tc.table_name = %s
            ORDER BY tc.constraint_type, tc.constraint_name
            """
            return self.execute_safe_query(sql, (schema, table_name))
        except Exception as e:
            logger.warning(f"获取约束信息失败: {e}")
            return []
    
    def test_connection(self) -> bool:
        """测试数据库连接"""
        try:
            result = self.execute_safe_query("SELECT 1 as test_connection")
            return len(result) > 0 and result[0].get('test_connection') == 1
        except Exception as e:
            logger.error(f"连接测试失败: {e}")
            return False
    
    def get_table_relationships(self, schema: str = None) -> List[Dict[str, Any]]:
        """获取表间关系信息"""
        if schema is None:
            schema = self.DEFAULT_SCHEMA
        
        # 验证schema访问权限
        if not self._is_schema_allowed(schema):
            raise ValueError(f"没有权限访问模式: {schema}")
        
        sql = """
        SELECT
            tc.table_name as child_table,
            kcu.column_name as child_column,
            ccu.table_name as parent_table,
            ccu.column_name as parent_column,
            tc.constraint_name,
            tc.constraint_type
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
        JOIN information_schema.constraint_column_usage ccu
            ON tc.constraint_name = ccu.constraint_name
            AND tc.table_schema = ccu.table_schema
        WHERE tc.constraint_type = 'FOREIGN KEY'
            AND tc.table_schema = %s
        ORDER BY tc.table_name, kcu.column_name
        """
        
        try:
            results = self.execute_query(sql, (schema,), use_cache=True)
            logger.info(f"获取到 {len(results)} 个表关系")
            return results
        except Exception as e:
            logger.error(f"获取表关系失败: {e}")
            return []

