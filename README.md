# InsightBlog

> 基于 Vue 3、TypeScript、FastAPI 与 PostgreSQL 构建的全栈个人博客和内容管理系统。

![Vue](https://img.shields.io/badge/Vue-3.5-42b883?logo=vuedotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-6.0-3178c6?logo=typescript&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.139-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169e1?logo=postgresql&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-d71f00)

InsightBlog 是一个面向**单作者场景**的个人博客。项目从文章 CRUD MVP 逐步演进，现已包含完整博客前台、文章管理后台、匿名互动、流量看板、SEO、数据库迁移和性能压测能力。

项目当前不提供访客注册。公开访客可以阅读、点赞和评论，管理员通过独立管理密钥维护文章、分类、标签和评论。

## 界面展示

### 博客首页

![InsightBlog 博客首页](docs/assets/insightblog-home.png)

## 项目亮点

- 使用 Vue 3 + TypeScript 构建响应式博客前台与管理后台。
- 支持 Markdown、代码高亮、文章目录、搜索、归档、分类和标签。
- 基于匿名访客标识实现访问去重、文章点赞、评论及评论点赞。
- 使用 PostgreSQL、Alembic 和 SQLAlchemy 连接池完成生产数据库适配。
- 使用预聚合子查询解决后台统计 N+1，将约 800+ 条 SQL 降至固定 8 条。
- 使用 `selectinload` 批量加载分类和标签，避免文章列表关联查询放大。
- 使用聚合子查询和相关 `EXISTS` 优化评论点赞统计。
- 为文章详情和后台统计实现线程安全 TTL 缓存，支持容量限制、防击穿和主动失效。
- 使用 Locust 建立固定负载模型，记录 RPS、P95、P99 与错误率。

## 功能概览

### 博客前台

- 文章列表、分页与详情
- 草稿和发布状态隔离
- 标题关键词搜索
- 分类、标签和时间归档
- Markdown 渲染与代码高亮
- 自动文章目录
- 上一篇、下一篇和随机文章
- 明暗主题、响应式布局和 404 页面
- RSS、Sitemap、robots.txt 和页面 SEO 信息

### 访客互动

- 匿名访客标识与稳定访客昵称
- 同一访客同一天访问同一文章只计一次
- 文章点赞与取消点赞
- 匿名评论
- 评论点赞与取消点赞

### 管理后台

- 文章新增、编辑、删除和发布管理
- 分类与标签管理
- 评论管理
- 总访问量、今日访问量与独立访客统计
- 访问趋势、热门文章和最近评论

## 技术栈

| 层次 | 技术 |
|---|---|
| Web 前端 | Vue 3、TypeScript、Vite、Vue Router、Pinia、Axios |
| 内容渲染 | marked、DOMPurify、highlight.js |
| API 后端 | Python、FastAPI、Pydantic |
| 数据访问 | SQLAlchemy 2.0、psycopg 3 |
| 数据库 | SQLite（开发/测试）、PostgreSQL（生产） |
| 数据库迁移 | Alembic |
| 测试 | pytest、Vitest、Locust |
| 部署支持 | Docker Compose |

## 系统架构

```mermaid
flowchart LR
    Visitor["匿名访客"] --> Frontend["Vue 3 + TypeScript"]
    Admin["管理员"] --> Frontend
    Frontend -->|"Axios / JSON API"| Backend["FastAPI"]
    Backend --> Schema["Pydantic 校验"]
    Backend --> Cache["进程内 TTL Cache"]
    Backend --> ORM["SQLAlchemy ORM"]
    ORM --> Database["PostgreSQL / SQLite"]
    Alembic["Alembic"] --> Database
    Locust["Locust"] --> Backend
```

## 数据库设计

```mermaid
erDiagram
    CATEGORIES ||--o{ ARTICLES : contains
    ARTICLES ||--o{ ARTICLE_TAGS : has
    TAGS ||--o{ ARTICLE_TAGS : assigned
    ARTICLES ||--o{ ARTICLE_VIEWS : receives
    ARTICLES ||--o{ ARTICLE_LIKES : receives
    ARTICLES ||--o{ COMMENTS : has
    COMMENTS ||--o{ COMMENT_LIKES : receives
```

| 数据表 | 用途 | 关键约束 |
|---|---|---|
| `categories` | 文章分类 | name、slug 唯一 |
| `tags` | 文章标签 | name、slug 唯一 |
| `articles` | 文章内容 | slug 唯一，status 有索引 |
| `article_tags` | 文章与标签关联 | 复合主键避免重复关联 |
| `article_views` | 文章日访问记录 | article + visitor + date 唯一 |
| `article_likes` | 文章点赞 | article + visitor 唯一 |
| `comments` | 匿名评论 | 关联文章，支持可见状态 |
| `comment_likes` | 评论点赞 | comment + visitor 唯一 |

重复访问和点赞最终由数据库唯一约束控制，避免并发请求下“先查询、后写入”产生竞态条件。

## 项目结构

```text
InsightBlog/
├─ app/
│  ├─ main.py             # FastAPI 应用、文章与分类标签接口
│  ├─ engagement.py       # 浏览、点赞、评论与后台统计
│  ├─ models.py           # SQLAlchemy 数据模型
│  ├─ schemas.py          # Pydantic 请求和响应模型
│  ├─ database.py         # 数据库连接和 Session
│  ├─ cache.py            # 线程安全 TTL 缓存
│  └─ security.py         # 管理密钥校验
├─ frontend/
│  └─ src/
│     ├─ api/             # Axios API 封装
│     ├─ components/      # 可复用组件
│     ├─ stores/          # Pinia 状态
│     ├─ types/           # TypeScript 类型
│     ├─ utils/           # Markdown、SEO、访客标识工具
│     └─ views/           # 路由页面
├─ migrations/            # Alembic 数据库迁移
├─ performance/           # Locust 压测脚本
├─ tests/                 # 后端自动化测试
├─ docs/                  # 项目与部署文档
├─ compose.postgres.yml   # PostgreSQL 容器配置
├─ .env_example           # 后端环境变量示例
└─ requirements.txt       # Python 依赖
```

## 快速开始

### 环境要求

- Python 3.12 或兼容版本
- Node.js 20.19+ 或 22.12+
- npm
- 可选：Docker Desktop、PostgreSQL 17

### 1. 克隆项目

```powershell
git clone https://github.com/200820xmc/InsightBlog.git
cd InsightBlog
```

### 2. 启动后端（SQLite 开发模式）

创建并激活虚拟环境：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

如果 PowerShell 禁止执行激活脚本，也可以不激活虚拟环境，直接使用 `.\.venv\Scripts\python.exe` 执行后续命令。

安装依赖并创建本地配置：

```powershell
python -m pip install -r requirements.txt
Copy-Item .env_example .env
```

打开 `.env`，至少为本地管理员设置一个自己的密钥：

```env
APP_ENV=development
DATABASE_URL=sqlite:///./insight_blog.db
ADMIN_TOKEN=请替换成自己的管理密钥
```

启动 API：

```powershell
python -m uvicorn app.main:app --reload
```

启动成功后：

- API：http://127.0.0.1:8000
- Swagger：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

### 3. 启动前端

新建一个终端：

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

访问：http://127.0.0.1:5173

管理后台：http://127.0.0.1:5173/admin

进入后台时填写根目录 `.env` 中的 `ADMIN_TOKEN`。请勿把真实管理密钥提交到 Git。

## 使用 PostgreSQL

项目本地默认使用 SQLite，生产环境推荐使用 PostgreSQL。

### 1. 准备配置

复制配置文件：

```powershell
Copy-Item .env_example .env
```

编辑 `.env`：

```env
APP_ENV=production
DATABASE_URL=postgresql+psycopg://insightblog:你的密码@127.0.0.1:5432/insightblog
POSTGRES_DB=insightblog
POSTGRES_USER=insightblog
POSTGRES_PASSWORD=你的密码
POSTGRES_PORT=5432
ADMIN_TOKEN=一个足够长的随机管理密钥
```

### 2. 启动 PostgreSQL

```powershell
docker compose -f compose.postgres.yml up -d
docker compose -f compose.postgres.yml ps
```

### 3. 执行迁移并启动 API

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

生产模式不会自动创建数据表，必须先执行 Alembic 迁移。修改 `DATABASE_URL` 只会切换数据库连接，不会自动复制原 SQLite 数据。

更完整的说明见 [PostgreSQL 部署文档](docs/postgresql-deployment.md)。

## 环境变量

| 变量 | 默认值 | 说明 |
|---|---|---|
| `APP_ENV` | `development` | `production` 模式强制要求数据库地址 |
| `DATABASE_URL` | SQLite 本地文件 | SQLAlchemy 数据库连接地址 |
| `ADMIN_TOKEN` | `local-dev-token` | 管理接口密钥，生产必须替换 |
| `SITE_URL` | `http://localhost:5173` | RSS 和 Sitemap 使用的公开站点地址 |
| `DB_POOL_SIZE` | `5` | PostgreSQL 常驻连接数 |
| `DB_MAX_OVERFLOW` | `10` | 连接池临时溢出连接数 |
| `DB_POOL_RECYCLE` | `1800` | 数据库连接回收时间（秒） |
| `ARTICLE_DETAIL_CACHE_TTL` | `60` | 文章详情缓存时间（秒） |
| `ANALYTICS_CACHE_TTL` | `30` | 后台统计缓存时间（秒） |
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000` | 前端访问的 API 地址 |

`.env_example` 是配置契约，只保存变量名称和安全示例；`.env` 保存真实本地配置，已被 `.gitignore` 忽略。

## 测试

### 后端测试

```powershell
.\.venv\Scripts\python.exe -m pytest
```

### 前端测试

```powershell
cd frontend
npm test
```

### 前端生产构建

```powershell
cd frontend
npm run build
```

## 性能优化

### 后台统计预聚合

初始实现对每篇文章分别查询浏览、点赞和评论，SQL 数量随文章数量线性增长。优化后分别按 `article_id` 预聚合三类互动数据，再与文章进行一次 `LEFT JOIN`：

```text
后台统计 SQL：约 800+ → 固定 8 条
未缓存 P95 / P99：120ms / 190ms
缓存后 P95 / P99：18ms / 20ms
```

### 关联数据批量加载

文章列表通过 `selectinload` 批量加载分类和标签，避免 ORM 懒加载导致的 N+1：

```text
文章列表：固定约 4 条 SQL
P95：91ms → 51ms
P99：120ms → 81ms
```

### 评论点赞聚合

评论点赞数使用按 `comment_id` 聚合的子查询，当前访客点赞状态使用相关 `EXISTS`：

```text
20 条评论：固定约 2 条 SQL
```

### TTL 缓存

文章详情和后台统计使用单 Worker 进程内 TTL 缓存：

- `RLock` 保证进程内线程安全
- `get_or_create` 降低热点 Key 过期时的缓存击穿
- 最大容量限制避免缓存无限增长
- 写操作成功后主动失效相关缓存
- 使用短 TTL 作为最终一致性兜底

当前缓存只适合单 Worker。多 Worker 或多实例部署时应迁移到 Redis，统一缓存数据与失效通知。

## Locust 压测结果

测试条件：

```text
305 篇性能测试文章
30 个并发用户
10 用户/秒启动
15 秒预热，预热后清零统计
60 秒正式采样
本机 PostgreSQL
单 Worker，关闭 reload
```

固定流量模型：

```text
60% 文章列表
25% 文章详情
10% 标题搜索
 5% 互动写入
```

最终结果：

| 指标 | 结果 |
|---|---:|
| 请求数 | 8,045 |
| 吞吐量 | 134.85 RPS |
| P50 | 17ms |
| P95 | 39ms |
| P99 | 56ms |
| 错误率 | 0% |

> 以上数据来自本机固定条件下的性能实验，不代表公网生产环境容量。305 篇文章是临时性能数据集，测试完成后已恢复原业务数据。

## API 示例

获取已发布文章：

```http
GET /articles?page=1&page_size=10&status=published
```

标题搜索：

```http
GET /articles?page=1&page_size=10&status=published&keyword=FastAPI
```

获取文章详情：

```http
GET /articles/slug/{article_slug}
```

受保护的管理接口需要请求头：

```http
X-Admin-Token: your-admin-token
```

完整接口可以在服务启动后通过 Swagger 查看：http://127.0.0.1:8000/docs

## 安全说明

- 不要提交 `.env`、数据库文件、备份文件或真实管理密钥。
- 生产环境必须使用 HTTPS 并替换默认 `ADMIN_TOKEN`。
- Markdown 内容在前端通过 DOMPurify 清洗，降低持久型 XSS 风险。
- 匿名访客 ID 用于低成本互动去重，不是可靠的登录身份。
- 当前静态管理密钥适合单作者 MVP；公开部署还应增加登录限流、密钥轮换、审计日志和更安全的 Cookie 会话。
- 评论公开上线前建议增加频率限制、验证码或审核机制。

## 后续计划

- [ ] 将多进程共享缓存迁移到 Redis
- [ ] 增加结构化日志、Request ID 和管理审计
- [ ] 增加评论限流、审核与反垃圾策略
- [ ] 增加缓存命中率、连接池等待和慢 SQL 监控
- [ ] 增加 CI，自动执行后端测试、前端测试与构建
- [ ] 图片迁移到对象存储并接入 CDN
- [ ] 搜索需求增长后评估 PostgreSQL 全文搜索

## 作者

- GitHub：[@200820xmc](https://github.com/200820xmc)

如果这个项目对你有帮助，欢迎提交 Issue 或 Star。
