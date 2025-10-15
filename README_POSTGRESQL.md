# 数据库 MCP 服务 - PostgreSQL支持

这是一个支持多种数据库的 MCP (Model Context Protocol) 服务，专为 Cursor 设计。目前支持：
- **达梦数据库 (DM)**
- **PostgreSQL**

## 功能特性

- **多数据库支持**: 支持达梦数据库和PostgreSQL，通过环境变量轻松切换
- **Cursor 专用集成**: 专为 Cursor MCP 协议设计的数据库服务
- **多种安全模式**: 支持只读、限制写入、完全访问三种安全级别
- **表结构查询**: 获取数据库表的详细结构信息
- **文档生成**: 生成 Markdown、JSON、SQL 格式的表结构文档
- **数据库概览**: 生成整个数据库的概览文档
- **SQL 查询执行**: 根据安全模式执行不同级别的 SQL 操作

## PostgreSQL 配置

### 1. 安装依赖

```bash
cd dm_mcp
pip install -r requirements.txt
```

**注意**: 如果你只使用PostgreSQL，不需要安装dmPython。如果使用达梦数据库，请参考主README中的达梦数据库配置说明。

### 2. 在 Cursor 中配置 PostgreSQL

在 Cursor 的设置中找到 MCP 配置，添加以下内容：

```json
{
  "mcpServers": {
    "postgresql-mcp": {
      "command": "python",
      "args": ["E:/workspace/coding/dm_mcp/main.py"],
      "env": {
        "DB_TYPE": "postgresql",
        "PG_HOST": "localhost",
        "PG_PORT": "5432",
        "PG_USERNAME": "postgres",
        "PG_PASSWORD": "your_password",
        "PG_DATABASE": "your_database",
        "PG_SECURITY_MODE": "readonly",
        "PG_ALLOWED_SCHEMAS": "public",
        "PG_ENABLE_QUERY_LOG": "false",
        "PG_MAX_RESULT_ROWS": "1000"
      }
    }
  }
}
```

### 3. 环境变量说明

#### PostgreSQL环境变量

**必需环境变量：**
- `DB_TYPE`: 数据库类型，设置为 `postgresql`
- `PG_HOST`: PostgreSQL服务器地址
- `PG_PORT`: PostgreSQL端口（默认5432）
- `PG_USERNAME`: PostgreSQL用户名
- `PG_PASSWORD`: PostgreSQL密码
- `PG_DATABASE`: 数据库名称

**可选环境变量：**
- `PG_SECURITY_MODE`: 安全模式 (readonly/limited_write/full_access，默认：readonly)
- `PG_ALLOWED_SCHEMAS`: 允许访问的模式列表，支持三种配置方式：
  - `"*"`: 允许访问所有有权限的模式（推荐）
  - `"auto"`: 自动发现有权限的模式  
  - `"public,myschema"`: 明确指定模式列表（逗号分隔）
- `PG_CONNECT_TIMEOUT`: 连接超时时间（秒，默认：30）
- `PG_QUERY_TIMEOUT`: 查询超时时间（秒，默认：60）
- `PG_MAX_RETRIES`: 最大重试次数（默认：3）
- `PG_ENABLE_QUERY_LOG`: 是否启用查询日志（true/false，默认：false）
- `PG_MAX_RESULT_ROWS`: 最大返回行数（默认：1000）

#### 达梦数据库环境变量

**必需环境变量：**
- `DB_TYPE`: 数据库类型，设置为 `dameng`
- `DAMENG_HOST`: 达梦数据库服务器地址
- `DAMENG_PORT`: 达梦数据库端口
- `DAMENG_USERNAME`: 达梦数据库用户名
- `DAMENG_PASSWORD`: 达梦数据库密码
- `DAMENG_DATABASE`: 数据库实例名（默认：DAMENG）

**可选环境变量：**（同PostgreSQL，但使用`DAMENG_`前缀）

## 配置示例

### PostgreSQL 生产环境配置

```json
{
  "mcpServers": {
    "postgresql-prod": {
      "command": "python",
      "args": ["path/to/main.py"],
      "env": {
        "DB_TYPE": "postgresql",
        "PG_HOST": "prod-pg.company.com",
        "PG_PORT": "5432",
        "PG_USERNAME": "readonly_user",
        "PG_PASSWORD": "secure_password",
        "PG_DATABASE": "production_db",
        "PG_SECURITY_MODE": "readonly",
        "PG_ALLOWED_SCHEMAS": "public,app_schema",
        "PG_ENABLE_QUERY_LOG": "false",
        "PG_MAX_RESULT_ROWS": "1000"
      }
    }
  }
}
```

### PostgreSQL 开发环境配置

```json
{
  "mcpServers": {
    "postgresql-dev": {
      "command": "python",
      "args": ["path/to/main.py"],
      "env": {
        "DB_TYPE": "postgresql",
        "PG_HOST": "localhost",
        "PG_PORT": "5432",
        "PG_USERNAME": "dev_user",
        "PG_PASSWORD": "dev_password",
        "PG_DATABASE": "dev_db",
        "PG_SECURITY_MODE": "limited_write",
        "PG_ALLOWED_SCHEMAS": "*",
        "PG_ENABLE_QUERY_LOG": "true",
        "PG_MAX_RESULT_ROWS": "100"
      }
    }
  }
}
```

### 同时配置达梦和PostgreSQL

你可以在同一个Cursor配置中同时配置多个数据库服务：

```json
{
  "mcpServers": {
    "dameng-mcp": {
      "command": "python",
      "args": ["path/to/main.py"],
      "env": {
        "DB_TYPE": "dameng",
        "DAMENG_HOST": "dm-server.company.com",
        "DAMENG_PORT": "5236",
        "DAMENG_USERNAME": "SYSDBA",
        "DAMENG_PASSWORD": "password",
        "DAMENG_DATABASE": "DAMENG",
        "DAMENG_SECURITY_MODE": "readonly",
        "DAMENG_ALLOWED_SCHEMAS": "SYSDBA"
      }
    },
    "postgresql-mcp": {
      "command": "python",
      "args": ["path/to/main.py"],
      "env": {
        "DB_TYPE": "postgresql",
        "PG_HOST": "pg-server.company.com",
        "PG_PORT": "5432",
        "PG_USERNAME": "postgres",
        "PG_PASSWORD": "password",
        "PG_DATABASE": "mydb",
        "PG_SECURITY_MODE": "readonly",
        "PG_ALLOWED_SCHEMAS": "public"
      }
    }
  }
}
```

## 安全模式

### 1. 只读模式 (readonly) - 默认模式
- 仅允许 SELECT、SHOW、DESCRIBE、EXPLAIN 等查询操作
- 禁止所有写入和危险操作
- 适用于数据分析和报表查询

### 2. 限制写入模式 (limited_write)
- 允许 SELECT、INSERT、UPDATE 操作
- 禁止 DELETE、DROP、CREATE、ALTER 等危险操作
- 适用于需要数据录入但要保护结构的场景

### 3. 完全访问模式 (full_access)
- 允许所有 SQL 操作
- 谨慎使用，仅在完全信任的环境中启用
- 适用于数据库管理和维护

## 可用工具

所有工具对达梦数据库和PostgreSQL都可用：

### 基础功能
1. **test_connection**: 测试数据库连接
2. **get_security_info**: 获取当前安全配置信息
3. **list_schemas**: 获取用户有权限访问的所有数据库模式
4. **list_tables**: 列出指定模式中的所有表
5. **describe_table**: 获取表的详细结构信息
6. **execute_query**: 执行 SQL 语句（受安全模式限制）

### 文档生成功能
7. **generate_table_doc**: 生成表结构文档
8. **generate_database_overview**: 生成数据库概览文档
9. **generate_relationship_doc**: 生成数据库表关系图文档（支持Mermaid格式）
10. **batch_generate_table_docs**: 批量生成多个表的文档

### 导出功能
11. **export_to_excel**: 导出表结构或数据为Excel格式

### 缓存管理功能
12. **get_cache_info**: 获取查询缓存统计信息
13. **clear_cache**: 清空查询缓存

## 使用示例

### PostgreSQL示例

```
@postgresql-mcp 获取当前安全配置信息
@postgresql-mcp 列出 public 模式中的所有表
@postgresql-mcp 描述 users 表的结构
@postgresql-mcp 查询用户表前10条记录
@postgresql-mcp 为users表生成Markdown文档
```

### 达梦数据库示例

```
@dameng-mcp 获取当前安全配置信息
@dameng-mcp 列出 SYSDBA 模式中的所有表
@dameng-mcp 描述 T_USER 表的结构
@dameng-mcp 查询T_USER表前10条记录
@dameng-mcp 为T_USER表生成Markdown文档
```

## PostgreSQL与达梦数据库的差异

| 特性 | PostgreSQL | 达梦数据库 |
|------|-----------|----------|
| 默认模式 | public | SYSDBA |
| 端口 | 5432 | 5236 |
| 环境变量前缀 | PG_ | DAMENG_ |
| 系统表 | information_schema, pg_catalog | USER_*, ALL_* |
| 连接方式 | psycopg2 | dmPython |

## 架构说明

本项目采用适配器模式，支持多种数据库：

```
┌─────────────────┐
│   main.py       │
│   (MCP Server)  │
└────────┬────────┘
         │
    ┌────▼─────┐
    │database.py│
    │(工厂模式) │
    └────┬─────┘
         │
    ┌────▼───────────────────┐
    │DatabaseAdapter (基类)  │
    └────┬───────────────────┘
         │
    ┌────▼────────┬──────────▼────────┐
    │DamengAdapter│PostgreSQLAdapter  │
    │(达梦实现)   │(PostgreSQL实现)   │
    └─────────────┴───────────────────┘
```

## 技术栈

- **Python**: 3.8+
- **MCP协议**: mcp>=1.15.0
- **PostgreSQL驱动**: psycopg2-binary>=2.9.0
- **达梦驱动**: dmPython>=2.3.0
- **配置管理**: pydantic>=2.0.0
- **文档生成**: pandas, jinja2, openpyxl

## 故障排除

### PostgreSQL连接问题

1. **连接被拒绝**
   - 检查PostgreSQL服务是否运行
   - 检查防火墙设置
   - 验证pg_hba.conf配置

2. **认证失败**
   - 验证用户名和密码
   - 检查用户权限
   - 确认数据库存在

3. **模式访问问题**
   - 检查用户对模式的访问权限
   - 使用`PG_ALLOWED_SCHEMAS`明确指定可访问的模式

### 达梦数据库连接问题

请参考主README中的故障排除章节。

## 贡献

欢迎贡献代码、报告问题或提出建议！

## 许可证

本项目基于 [MIT 许可证](./LICENSE) 开源发布。

---

**版本**: 3.0.0  
**更新时间**: 2025-10-15  
**新增功能**: PostgreSQL支持，多数据库适配器架构

