# 使用指南

本指南将帮助你快速上手使用支持多数据库的MCP服务。

## 📦 1. 安装依赖

### 1.1 安装Python依赖

```bash
cd dm_mcp
pip install -r requirements.txt
```

### 1.2 特殊依赖说明

#### 如果使用PostgreSQL
无需特殊配置，`psycopg2-binary` 会自动安装。

#### 如果使用MySQL
无需特殊配置，`PyMySQL` 会自动安装。

#### 如果使用达梦数据库（Windows系统）
需要复制达梦DLL文件：

```powershell
# 将达梦驱动 DLL 复制到 Python 包目录
Copy-Item "C:\Program Files\dmdbms\drivers\dpi\*.dll" `
          "C:\users\你的用户名\appdata\roaming\python\python版本\site-packages\" -Force
```

验证安装：
```python
import dmPython
print("dmPython 导入成功!")
```

---

## ⚙️ 2. 配置数据库连接

### 2.1 PostgreSQL 配置

在 Cursor 的设置中 (Ctrl+Shift+J 或 Cmd+Shift+J)，找到 MCP 配置，添加：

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
        "PG_MAX_RESULT_ROWS": "1000"
      }
    }
  }
}
```

**重要参数说明：**
- `DB_TYPE`: 必须设置为 `"postgresql"`
- `PG_HOST`: PostgreSQL服务器地址
- `PG_PORT`: 端口，默认5432
- `PG_SECURITY_MODE`: 
  - `"readonly"` - 只读模式（推荐）
  - `"limited_write"` - 允许INSERT/UPDATE
  - `"full_access"` - 完全访问（谨慎使用）
- `PG_ALLOWED_SCHEMAS`: 
  - `"*"` - 所有模式
  - `"public"` - 只访问public模式
  - `"public,myschema"` - 多个模式（逗号分隔）

### 2.2 MySQL 配置

```json
{
  "mcpServers": {
    "mysql-mcp": {
      "command": "python",
      "args": ["E:/workspace/coding/dm_mcp/main.py"],
      "env": {
        "DB_TYPE": "mysql",
        "MYSQL_HOST": "localhost",
        "MYSQL_PORT": "3306",
        "MYSQL_USERNAME": "root",
        "MYSQL_PASSWORD": "your_password",
        "MYSQL_DATABASE": "your_database",
        "MYSQL_SECURITY_MODE": "readonly",
        "MYSQL_ALLOWED_SCHEMAS": "*",
        "MYSQL_MAX_RESULT_ROWS": "1000"
      }
    }
  }
}
```

**重要参数说明：**
- `DB_TYPE`: 必须设置为 `"mysql"`
- `MYSQL_HOST`: MySQL服务器地址
- `MYSQL_PORT`: 端口，默认3306
- `MYSQL_SECURITY_MODE`: 
  - `"readonly"` - 只读模式（推荐）
  - `"limited_write"` - 允许INSERT/UPDATE
  - `"full_access"` - 完全访问（谨慎使用）
- `MYSQL_ALLOWED_SCHEMAS`: 
  - `"*"` - 所有数据库
  - `"mydb"` - 只访问指定数据库
  - `"mydb,testdb"` - 多个数据库（逗号分隔）

### 2.3 达梦数据库配置

```json
{
  "mcpServers": {
    "dameng-mcp": {
      "command": "python",
      "args": ["E:/workspace/coding/dm_mcp/main.py"],
      "env": {
        "DB_TYPE": "dameng",
        "DAMENG_HOST": "192.168.1.100",
        "DAMENG_PORT": "5236",
        "DAMENG_USERNAME": "SYSDBA",
        "DAMENG_PASSWORD": "your_password",
        "DAMENG_DATABASE": "DAMENG",
        "DAMENG_SECURITY_MODE": "readonly",
        "DAMENG_ALLOWED_SCHEMAS": "SYSDBA",
        "DAMENG_MAX_RESULT_ROWS": "1000"
      }
    }
  }
}
```

### 2.4 同时使用多个数据库

你可以配置多个MCP服务：

```json
{
  "mcpServers": {
    "my-postgres": {
      "command": "python",
      "args": ["E:/workspace/coding/dm_mcp/main.py"],
      "env": {
        "DB_TYPE": "postgresql",
        "PG_HOST": "localhost",
        "PG_PORT": "5432",
        "PG_USERNAME": "postgres",
        "PG_PASSWORD": "pg_password",
        "PG_DATABASE": "mydb",
        "PG_SECURITY_MODE": "readonly",
        "PG_ALLOWED_SCHEMAS": "public"
      }
    },
    "my-mysql": {
      "command": "python",
      "args": ["E:/workspace/coding/dm_mcp/main.py"],
      "env": {
        "DB_TYPE": "mysql",
        "MYSQL_HOST": "localhost",
        "MYSQL_PORT": "3306",
        "MYSQL_USERNAME": "root",
        "MYSQL_PASSWORD": "mysql_password",
        "MYSQL_DATABASE": "mydb",
        "MYSQL_SECURITY_MODE": "readonly",
        "MYSQL_ALLOWED_SCHEMAS": "*"
      }
    },
    "my-dameng": {
      "command": "python",
      "args": ["E:/workspace/coding/dm_mcp/main.py"],
      "env": {
        "DB_TYPE": "dameng",
        "DAMENG_HOST": "dm-server",
        "DAMENG_PORT": "5236",
        "DAMENG_USERNAME": "SYSDBA",
        "DAMENG_PASSWORD": "dm_password",
        "DAMENG_DATABASE": "DAMENG",
        "DAMENG_SECURITY_MODE": "readonly",
        "DAMENG_ALLOWED_SCHEMAS": "SYSDBA"
      }
    }
  }
}
```

---

## 🎯 3. 在 Cursor 中使用

### 3.1 测试连接

在 Cursor 中输入：

```
@postgresql-mcp 测试数据库连接
```

或

```
@dameng-mcp 测试数据库连接
```

预期输出：
```
✅ PostgreSQL数据库连接测试: 成功
```

### 3.2 查看安全配置

```
@postgresql-mcp 获取当前安全配置信息
```

预期输出：
```
当前安全配置信息:

安全模式: readonly
只读模式: 是
允许写入操作: 否
允许危险操作: 否
允许访问的模式: public
最大返回行数: 1000
查询日志: 禁用
```

### 3.3 基础查询操作

#### 列出所有模式
```
@postgresql-mcp 获取所有可访问的数据库模式
```

#### 列出表
```
@postgresql-mcp 列出 public 模式中的所有表
```

#### 查看表结构
```
@postgresql-mcp 描述 users 表的结构
```

预期输出示例：
```
表 'users' 结构信息:

字段列表:
- id (integer) NOT NULL [主键]
- username (character varying) NOT NULL
- email (character varying) 
- created_at (timestamp without time zone) 

索引 (2 个):
- users_pkey [唯一]
- users_email_idx

约束 (1 个):
- users_pkey (PRIMARY KEY)
```

#### 执行查询
```
@postgresql-mcp 查询 users 表的前10条记录
```

或更具体的SQL：
```
@postgresql-mcp 执行SQL: SELECT username, email FROM users WHERE created_at > '2024-01-01' LIMIT 10
```

---

## 📄 4. 文档生成功能

### 4.1 生成单表文档

#### Markdown格式
```
@postgresql-mcp 为 users 表生成 Markdown 文档
```

#### JSON格式
```
@postgresql-mcp 为 users 表生成 JSON 格式的文档
```

#### SQL格式
```
@postgresql-mcp 为 users 表生成 SQL 创建语句
```

文档会保存在 `dm_mcp/docs/` 目录下。

### 4.2 批量生成文档

```
@postgresql-mcp 批量生成 users、orders、products 表的 Markdown 文档
```

### 4.3 生成数据库概览

```
@postgresql-mcp 生成 public 模式的数据库概览文档
```

生成的概览包含：
- 所有表的列表
- 每个表的基本信息
- 统计信息

### 4.4 生成表关系图

```
@postgresql-mcp 生成 public 模式的表关系图文档
```

生成 Mermaid 格式的ER图，可以在支持Mermaid的编辑器中查看。

---

## 📊 5. 数据导出功能

### 5.1 导出表结构到Excel

```
@postgresql-mcp 导出 users 表的结构到 Excel
```

### 5.2 导出表数据到Excel

```
@postgresql-mcp 导出 users 表的数据到 Excel，限制1000行
```

### 5.3 同时导出结构和数据

```
@postgresql-mcp 导出 users 表的结构和数据到 Excel
```

Excel文件会保存在 `dm_mcp/docs/` 目录下。

---

## 🔐 6. 安全模式说明

### 6.1 只读模式 (readonly) - 推荐

**允许的操作：**
- ✅ SELECT 查询
- ✅ SHOW 命令
- ✅ DESCRIBE 命令
- ✅ EXPLAIN 命令

**禁止的操作：**
- ❌ INSERT
- ❌ UPDATE
- ❌ DELETE
- ❌ DROP
- ❌ CREATE
- ❌ ALTER

**使用场景：**
- 生产环境数据查询
- 数据分析
- 报表生成
- 数据探索

**配置：**
```json
"PG_SECURITY_MODE": "readonly"
```

### 6.2 限制写入模式 (limited_write)

**允许的操作：**
- ✅ SELECT 查询
- ✅ INSERT 插入
- ✅ UPDATE 更新

**禁止的操作：**
- ❌ DELETE
- ❌ DROP
- ❌ CREATE
- ❌ ALTER
- ❌ TRUNCATE

**使用场景：**
- 开发环境
- 数据录入
- 需要修改数据但保护结构

**配置：**
```json
"PG_SECURITY_MODE": "limited_write"
```

### 6.3 完全访问模式 (full_access) - 谨慎使用

**允许的操作：**
- ✅ 所有SQL操作

**使用场景：**
- 数据库管理
- 结构迁移
- 完全受信任的环境

**配置：**
```json
"PG_SECURITY_MODE": "full_access"
```

---

## 💡 7. 常用场景示例

### 场景1: 数据探索

```
1. @postgresql-mcp 列出 public 模式中的所有表
2. @postgresql-mcp 描述 users 表的结构
3. @postgresql-mcp 查询 users 表的前10条记录
4. @postgresql-mcp 为 users 表生成 Markdown 文档
```

### 场景2: 数据分析

```
1. @postgresql-mcp 执行SQL: SELECT COUNT(*) FROM users WHERE status = 'active'
2. @postgresql-mcp 执行SQL: SELECT DATE(created_at), COUNT(*) FROM orders GROUP BY DATE(created_at) ORDER BY DATE(created_at) DESC LIMIT 30
3. @postgresql-mcp 导出查询结果到 Excel
```

### 场景3: 数据库文档生成

```
1. @postgresql-mcp 生成 public 模式的数据库概览文档
2. @postgresql-mcp 生成 public 模式的表关系图文档
3. @postgresql-mcp 批量生成所有表的 Markdown 文档
```

### 场景4: 数据迁移准备

```
1. @postgresql-mcp 描述 users 表的结构
2. @postgresql-mcp 为 users 表生成 SQL 创建语句
3. @postgresql-mcp 导出 users 表的结构和数据到 Excel
```

---

## 🔍 8. 缓存管理

### 8.1 查看缓存信息

```
@postgresql-mcp 获取查询缓存统计信息
```

### 8.2 清空缓存

```
@postgresql-mcp 清空查询缓存
```

缓存功能可以提高重复查询的性能。

---

## ⚠️ 9. 常见问题

### Q1: 连接失败怎么办？

**检查清单：**
1. 数据库服务是否运行？
2. 网络是否可达？
3. 用户名密码是否正确？
4. 端口是否正确？
5. 防火墙是否允许？

**PostgreSQL特殊检查：**
- 检查 `pg_hba.conf` 配置
- 确认允许远程连接

**达梦数据库特殊检查（Windows）：**
- 确认已复制DLL文件
- 验证 dmPython 可以导入

### Q2: 提示权限不足？

检查：
1. 数据库用户权限
2. `ALLOWED_SCHEMAS` 配置
3. 安全模式设置

### Q3: 查询结果被截断？

调整 `MAX_RESULT_ROWS` 参数：
```json
"PG_MAX_RESULT_ROWS": "5000"
```

### Q4: 文档保存在哪里？

所有生成的文档保存在：
```
dm_mcp/docs/
```

### Q5: 如何查看日志？

启用查询日志：
```json
"PG_ENABLE_QUERY_LOG": "true"
```

然后在 Cursor 的开发者工具中查看MCP日志。

---

## 📚 10. 进阶使用

### 10.1 自定义查询超时

```json
"PG_CONNECT_TIMEOUT": "60",
"PG_QUERY_TIMEOUT": "300"
```

### 10.2 多Schema访问

```json
"PG_ALLOWED_SCHEMAS": "public,app_schema,reporting"
```

### 10.3 使用通配符

```json
"PG_ALLOWED_SCHEMAS": "*"
```

---

## 🎓 11. 最佳实践

### 11.1 生产环境
- ✅ 使用只读模式
- ✅ 限制返回行数
- ✅ 明确指定允许的Schema
- ✅ 禁用查询日志（避免敏感信息泄露）
- ✅ 使用专用的只读用户

```json
{
  "env": {
    "DB_TYPE": "postgresql",
    "PG_SECURITY_MODE": "readonly",
    "PG_ALLOWED_SCHEMAS": "public",
    "PG_MAX_RESULT_ROWS": "1000",
    "PG_ENABLE_QUERY_LOG": "false"
  }
}
```

### 11.2 开发环境
- ✅ 可以使用限制写入模式
- ✅ 启用查询日志便于调试
- ✅ 适当增加返回行数限制

```json
{
  "env": {
    "DB_TYPE": "postgresql",
    "PG_SECURITY_MODE": "limited_write",
    "PG_ALLOWED_SCHEMAS": "*",
    "PG_MAX_RESULT_ROWS": "5000",
    "PG_ENABLE_QUERY_LOG": "true"
  }
}
```

### 11.3 本地测试
- ✅ 可以使用完全访问模式
- ✅ 启用所有Schema

```json
{
  "env": {
    "DB_TYPE": "postgresql",
    "PG_SECURITY_MODE": "full_access",
    "PG_ALLOWED_SCHEMAS": "*",
    "PG_ENABLE_QUERY_LOG": "true"
  }
}
```

---

## 📞 12. 获取帮助

- 📖 主文档: [README.md](./README.md)
- 🐘 PostgreSQL专用: [README_POSTGRESQL.md](./README_POSTGRESQL.md)
- 📝 更新日志: [CHANGELOG_v3.0.0.md](./CHANGELOG_v3.0.0.md)
- 💻 示例配置: [cursor-config-postgresql-example.json](./cursor-config-postgresql-example.json)

---

**祝使用愉快！** 🎉

