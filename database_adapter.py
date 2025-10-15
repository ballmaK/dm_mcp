"""
数据库适配器基类和实现
支持多种数据库类型（达梦、PostgreSQL等）

Copyright (c) 2025 qyue
Licensed under the MIT License.
See LICENSE file in the project root for full license information.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from contextlib import contextmanager
import logging

logger = logging.getLogger(__name__)


class DatabaseAdapter(ABC):
    """数据库适配器基类"""
    
    @abstractmethod
    @contextmanager
    def get_connection(self):
        """获取数据库连接上下文管理器"""
        pass
    
    @abstractmethod
    def execute_query(self, sql: str, params: Optional[tuple] = None, use_cache: bool = True) -> List[Dict[str, Any]]:
        """执行查询语句"""
        pass
    
    @abstractmethod
    def execute_safe_query(self, sql: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """执行安全查询（强制只读）"""
        pass
    
    @abstractmethod
    def get_all_tables(self, schema: str = None) -> List[Dict[str, Any]]:
        """获取所有表信息"""
        pass
    
    @abstractmethod
    def get_table_structure(self, table_name: str, schema: str = None) -> List[Dict[str, Any]]:
        """获取表结构信息"""
        pass
    
    @abstractmethod
    def get_table_comment(self, table_name: str, schema: str = None) -> str:
        """获取表注释"""
        pass
    
    @abstractmethod
    def get_table_indexes(self, table_name: str, schema: str = None) -> List[Dict[str, Any]]:
        """获取表索引信息"""
        pass
    
    @abstractmethod
    def get_table_constraints(self, table_name: str, schema: str = None) -> List[Dict[str, Any]]:
        """获取表约束信息"""
        pass
    
    @abstractmethod
    def test_connection(self) -> bool:
        """测试数据库连接"""
        pass
    
    @abstractmethod
    def get_available_schemas(self) -> List[Dict[str, Any]]:
        """获取可用的数据库模式"""
        pass
    
    @abstractmethod
    def get_table_relationships(self, schema: str = None) -> List[Dict[str, Any]]:
        """获取表间关系信息"""
        pass
    
    def get_security_info(self) -> Dict[str, Any]:
        """获取安全配置信息（通用实现）"""
        return {
            "security_mode": self.config.security_mode.value,
            "allowed_schemas": self.config.allowed_schemas,
            "readonly_mode": self.config.is_readonly_mode(),
            "write_allowed": self.config.is_write_allowed(),
            "dangerous_operations_allowed": self.config.is_dangerous_operation_allowed(),
            "max_result_rows": self.config.max_result_rows,
            "query_log_enabled": self.config.enable_query_log
        }
    
    def get_cache_info(self) -> Dict[str, Any]:
        """获取缓存统计信息（通用实现）"""
        return self.query_cache.get_stats()
    
    def clear_cache(self):
        """清空查询缓存（通用实现）"""
        self.query_cache.clear()
        logger.info("查询缓存已清空")
    
    def _is_schema_allowed(self, schema: str) -> bool:
        """检查schema是否被允许访问（通用实现）"""
        # 如果配置为允许所有schema
        if self.config.is_all_schemas_allowed():
            return True
        
        # 如果配置为自动发现schema
        if self.config.is_auto_discover_schemas():
            return True  # 子类可以重写以实现更精确的检查
        
        # 否则检查是否在明确允许的列表中
        return schema in self.config.allowed_schemas
    
    def _get_allowed_schemas_display(self) -> str:
        """获取允许的schema的显示字符串（通用实现）"""
        if self.config.is_all_schemas_allowed():
            return "所有模式(*)"
        elif self.config.is_auto_discover_schemas():
            return "自动发现(auto)"
        else:
            return str(self.config.allowed_schemas)

