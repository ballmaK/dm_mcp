"""
数据库连接和查询模块
支持达梦数据库、PostgreSQL和MySQL，使用适配器模式
支持多种安全模式和灵活的访问控制

Copyright (c) 2025 qyue
Licensed under the MIT License.
See LICENSE file in the project root for full license information.
"""
from typing import Union
import logging
from config import get_config_instance, DatabaseType
from database_adapter import DatabaseAdapter

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def create_database_adapter() -> DatabaseAdapter:
    """
    工厂函数：根据配置创建相应的数据库适配器
    
    Returns:
        DatabaseAdapter: 数据库适配器实例（DamengAdapter、PostgreSQLAdapter或MySQLAdapter）
    """
    config = get_config_instance()
    
    if config.db_type == DatabaseType.DAMENG:
        from dameng_adapter import DamengAdapter
        logger.info("创建达梦数据库适配器")
        return DamengAdapter()
    elif config.db_type == DatabaseType.POSTGRESQL:
        from postgresql_adapter import PostgreSQLAdapter
        logger.info("创建PostgreSQL数据库适配器")
        return PostgreSQLAdapter()
    elif config.db_type == DatabaseType.MYSQL:
        from mysql_adapter import MySQLAdapter
        logger.info("创建MySQL数据库适配器")
        return MySQLAdapter()
    else:
        raise ValueError(f"不支持的数据库类型: {config.db_type}")


# 为了向后兼容，保留DamengDatabase类作为别名
class DamengDatabase:
    """数据库操作类（向后兼容的包装类）"""
    
    def __init__(self):
        # 使用工厂函数创建实际的适配器
        self._adapter = create_database_adapter()
    
    def __getattr__(self, name):
        """将所有方法调用委托给内部适配器"""
        return getattr(self._adapter, name)


# 全局数据库实例 - 延迟初始化以避免配置未就绪问题
_db_instance = None

def get_db_instance() -> Union[DatabaseAdapter, DamengDatabase]:
    """获取全局数据库实例"""
    global _db_instance
    if _db_instance is None:
        _db_instance = create_database_adapter()
    return _db_instance


# 保持向后兼容性
db = None  # 将在首次使用时初始化 
