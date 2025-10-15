# 更新日志 - v3.0.0

## PostgreSQL支持版本

**发布日期**: 2025-10-15  
**分支**: feature/postgresql-support  
**提交**: 23d8c0a

---

## 🎉 主要新特性

### 1. PostgreSQL数据库支持

本版本新增对PostgreSQL数据库的完整支持，与达梦数据库具有相同的功能特性：

- ✅ 表结构查询
- ✅ 数据查询执行
- ✅ 多种安全模式（只读/限制写入/完全访问）
- ✅ 文档生成（Markdown/JSON/SQL）
- ✅ 数据库概览生成
- ✅ 表关系图生成
- ✅ Excel导出
- ✅ 查询缓存

### 2. 架构重构 - 适配器模式

采用适配器模式重构整个数据库访问层，提供更好的扩展性：

```
DatabaseAdapter (基类)
    ├── DamengAdapter (达梦数据库实现)
    └── PostgreSQLAdapter (PostgreSQL实现)
```

### 3. 统一配置系统

通过环境变量轻松切换数据库类型：

- **达梦数据库**: `DB_TYPE=dameng` + `DAMENG_*` 环境变量
- **PostgreSQL**: `DB_TYPE=postgresql` + `PG_*` 环境变量

---

## 📦 新增文件

| 文件 | 说明 |
|------|------|
| `database_adapter.py` | 数据库适配器基类，定义统一接口 |
| `dameng_adapter.py` | 达梦数据库适配器实现 |
| `postgresql_adapter.py` | PostgreSQL数据库适配器实现 |
| `README_POSTGRESQL.md` | PostgreSQL详细配置文档 |
| `cursor-config-postgresql-example.json` | PostgreSQL配置示例 |
| `CHANGELOG_v3.0.0.md` | 本文件 |

---

## 🔄 修改文件

### config.py
- 新增 `DatabaseType` 枚举（dameng/postgresql）
- 重命名 `DamengConfig` → `DatabaseConfig`
- 支持根据 `DB_TYPE` 环境变量自动选择配置前缀
- 添加数据库类型验证器
- 自动设置默认数据库名

**关键变更:**
```python
# 新增
class DatabaseType(str, Enum):
    DAMENG = "dameng"
    POSTGRESQL = "postgresql"

# 支持多数据库配置
db_type: DatabaseType = Field(DatabaseType.DAMENG, ...)
```

### database.py
- 完全重构，采用工厂模式
- 实现 `create_database_adapter()` 工厂函数
- 根据配置动态创建对应的数据库适配器
- 保留 `DamengDatabase` 类作为向后兼容包装器

**关键变更:**
```python
def create_database_adapter() -> DatabaseAdapter:
    config = get_config_instance()
    if config.db_type == DatabaseType.DAMENG:
        return DamengAdapter()
    elif config.db_type == DatabaseType.POSTGRESQL:
        return PostgreSQLAdapter()
```

### requirements.txt
- 新增 `psycopg2-binary>=2.9.0` PostgreSQL驱动
- 更新注释说明各驱动用途

### README.md
- 更新标题为"数据库 MCP 服务"（不限于达梦）
- 添加支持的数据库列表
- 添加PostgreSQL快速开始指南
- 新增通用环境变量说明
- 分别说明达梦和PostgreSQL环境变量
- 更新架构图展示适配器模式
- 版本号升级至 3.0.0

---

## 🔧 环境变量变更

### 新增通用环境变量

| 变量名 | 说明 | 默认值 | 可选值 |
|--------|------|--------|--------|
| `DB_TYPE` | 数据库类型 | `dameng` | `dameng`, `postgresql` |

### PostgreSQL环境变量

**必需:**
- `PG_HOST` - PostgreSQL服务器地址
- `PG_PORT` - PostgreSQL端口
- `PG_USERNAME` - PostgreSQL用户名
- `PG_PASSWORD` - PostgreSQL密码
- `PG_DATABASE` - 数据库名称

**可选:**
- `PG_SECURITY_MODE` - 安全模式
- `PG_ALLOWED_SCHEMAS` - 允许访问的模式
- `PG_CONNECT_TIMEOUT` - 连接超时
- `PG_QUERY_TIMEOUT` - 查询超时
- `PG_MAX_RETRIES` - 最大重试次数
- `PG_ENABLE_QUERY_LOG` - 查询日志开关
- `PG_MAX_RESULT_ROWS` - 最大返回行数

### 达梦数据库环境变量

保持不变，使用 `DAMENG_` 前缀。

---

## 🔄 向后兼容性

### ✅ 完全向后兼容

1. **默认行为不变**: `DB_TYPE` 默认为 `dameng`，无需修改现有配置
2. **环境变量保持**: 所有 `DAMENG_*` 环境变量继续有效
3. **API兼容**: `get_db_instance()` 函数签名不变
4. **功能一致**: 所有原有功能在达梦数据库上保持一致

### 📝 升级建议

虽然完全向后兼容，但建议在配置中明确指定 `DB_TYPE`：

```json
{
  "env": {
    "DB_TYPE": "dameng",  // 明确指定
    "DAMENG_HOST": "...",
    ...
  }
}
```

---

## 🎯 使用示例

### PostgreSQL配置示例

```json
{
  "mcpServers": {
    "postgresql-mcp": {
      "command": "python",
      "args": ["path/to/main.py"],
      "env": {
        "DB_TYPE": "postgresql",
        "PG_HOST": "localhost",
        "PG_PORT": "5432",
        "PG_USERNAME": "postgres",
        "PG_PASSWORD": "your_password",
        "PG_DATABASE": "your_database",
        "PG_SECURITY_MODE": "readonly",
        "PG_ALLOWED_SCHEMAS": "public"
      }
    }
  }
}
```

### 同时使用达梦和PostgreSQL

```json
{
  "mcpServers": {
    "dameng-mcp": {
      "command": "python",
      "args": ["path/to/main.py"],
      "env": {
        "DB_TYPE": "dameng",
        "DAMENG_HOST": "...",
        ...
      }
    },
    "postgresql-mcp": {
      "command": "python",
      "args": ["path/to/main.py"],
      "env": {
        "DB_TYPE": "postgresql",
        "PG_HOST": "...",
        ...
      }
    }
  }
}
```

---

## 🏗️ 架构改进

### 设计模式

1. **适配器模式**: 统一不同数据库的访问接口
2. **工厂模式**: 动态创建数据库适配器实例
3. **策略模式**: SQL验证器根据安全模式执行不同策略

### 代码质量

- ✅ 无linting错误
- ✅ 类型注解完整
- ✅ 文档字符串齐全
- ✅ 错误处理健全
- ✅ 日志记录详细

### 可扩展性

未来可轻松添加更多数据库支持：
- MySQL
- Oracle
- SQL Server
- 其他...

只需：
1. 创建新的适配器类（继承 `DatabaseAdapter`）
2. 在 `DatabaseType` 枚举中添加类型
3. 在 `create_database_adapter()` 中添加分支
4. 添加相应的驱动依赖

---

## 📊 技术栈

| 组件 | 版本 | 用途 |
|------|------|------|
| Python | 3.8+ | 运行环境 |
| mcp | >=1.15.0 | MCP协议支持 |
| dmPython | >=2.3.0 | 达梦数据库驱动 |
| psycopg2-binary | >=2.9.0 | PostgreSQL驱动 |
| pydantic | >=2.0.0 | 配置验证 |
| pandas | >=2.0.0 | 数据处理 |
| openpyxl | >=3.1.0 | Excel导出 |

---

## 🐛 已知问题

无

---

## 📝 测试建议

### 测试达梦数据库功能
1. 验证原有配置继续工作
2. 测试所有工具（list_tables, describe_table等）
3. 测试文档生成功能
4. 测试不同安全模式

### 测试PostgreSQL功能
1. 使用示例配置连接PostgreSQL
2. 测试所有工具
3. 测试public和自定义schema
4. 测试不同安全模式

### 测试多数据库切换
1. 配置两个MCP服务（一个达梦，一个PostgreSQL）
2. 验证可以同时使用
3. 验证互不干扰

---

## 🙏 致谢

- 基于项目: kingbase-mcp
- 贡献者: qyue

---

## 📞 支持

如遇问题，请：
1. 查看 README.md 和 README_POSTGRESQL.md
2. 检查环境变量配置
3. 查看 Cursor 开发者工具中的日志
4. 提交 Issue

---

**注意**: 这是一个重大版本更新（3.0.0），但保持了完全的向后兼容性。

