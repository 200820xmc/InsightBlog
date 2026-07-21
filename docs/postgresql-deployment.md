# PostgreSQL 生产环境部署

生产环境使用 PostgreSQL，本地开发和自动化测试默认继续使用 SQLite。

## 1. 准备环境变量

把 `.env_example` 中需要的配置复制到 `.env`，至少修改以下内容：

```env
APP_ENV=production
DATABASE_URL=postgresql+psycopg://insightblog:你的密码@127.0.0.1:5432/insightblog
POSTGRES_DB=insightblog
POSTGRES_USER=insightblog
POSTGRES_PASSWORD=你的密码
ADMIN_TOKEN=一个足够长的随机管理密钥
```

如果使用云 PostgreSQL，只需要使用平台提供的 `DATABASE_URL`，无需设置
`POSTGRES_*`。程序也会自动兼容平台常见的 `postgres://` 地址。

## 2. 启动 PostgreSQL（自建数据库时）

```powershell
docker compose -f compose.postgres.yml up -d
docker compose -f compose.postgres.yml ps
```

## 3. 安装依赖并执行迁移

每次部署新版本都应先执行 `alembic upgrade head`，再启动 API：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

生产模式不会调用 `Base.metadata.create_all()`，数据库结构统一由 Alembic 管理。

## 4. 检查服务

请求 `GET /health`。成功响应应为：

```json
{"status":"ok","database":"connected"}
```

## 现有 SQLite 数据

修改 `DATABASE_URL` 只会切换数据库连接，不会复制 `insight_blog.db` 中的数据。
如需保留现有文章、分类、标签、评论及统计数据，必须另行执行一次数据迁移。
