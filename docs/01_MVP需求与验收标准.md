# 01 MVP 需求与验收标准

## 1. 文档定位

本文档承接《00 项目总览与开发路线》中的 V0.1 阶段，只定义第一个可运行版本（MVP）的需求范围和验收标准，不涉及用户系统、权限、Redis、工程分层、Docker 和 AI 功能。

MVP 阶段唯一目标：

```text
FastAPI 启动
    ↓
接收文章请求
    ↓
Pydantic 校验
    ↓
SQLAlchemy 操作 SQLite
    ↓
返回文章数据
```

只要完成文章的创建、查询、修改、删除，且项目可以真实启动并通过 Swagger 调用，MVP 即视为完成。

---

## 2. MVP 范围界定

### 2.1 本阶段包含

- FastAPI 应用可以启动
- SQLite 数据库连接
- Article 数据模型
- 创建文章接口
- 查询文章列表接口
- 查询文章详情接口
- 修改文章接口
- 删除文章接口
- Pydantic 请求与响应校验
- Swagger 自动生成文档

### 2.2 本阶段明确不包含

- 用户注册、登录、JWT
- 权限控制（作者、管理员）
- 分类、标签
- 分页、搜索、Slug
- 浏览量统计、热门排行
- 评论
- 文件上传
- Redis 缓存
- PostgreSQL、Alembic
- Service 层、Repository 层拆分
- 全局异常处理、统一响应结构
- 自动化测试（pytest）
- Docker 部署
- AI 相关功能

以上能力将在 V0.2 及之后阶段逐步引入，MVP 阶段刻意保持简单，避免过度设计。

---

## 3. 功能需求

### 3.1 数据模型：Article

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | int | 主键，自增 |
| title | string | 文章标题，必填 |
| content | text | 文章正文，必填 |
| created_at | datetime | 创建时间，自动生成 |
| updated_at | datetime | 更新时间，自动更新 |

说明：

- MVP 阶段字段最小化，不包含作者、分类、标签、状态等字段。
- `created_at` 与 `updated_at` 由数据库或 SQLAlchemy 自动维护，不由客户端传入。

---

### 3.2 接口需求

#### 3.2.1 创建文章

- 方法与路径：`POST /articles`
- 请求体：`title`、`content`
- 校验规则：
  - `title` 不能为空，长度建议限制在 1～200 字符
  - `content` 不能为空
- 成功响应：返回创建后的完整文章对象（包含 `id`、`created_at`、`updated_at`）
- 失败响应：请求体缺少必填字段或格式错误时，返回参数校验错误

#### 3.2.2 查询文章列表

- 方法与路径：`GET /articles`
- 请求参数：MVP 阶段不要求分页参数，直接返回全部文章
- 成功响应：返回文章对象列表，按 `id` 或 `created_at` 排序均可

#### 3.2.3 查询文章详情

- 方法与路径：`GET /articles/{id}`
- 成功响应：返回对应文章对象
- 失败响应：文章不存在时返回 404

#### 3.2.4 修改文章

- 方法与路径：`PUT /articles/{id}`
- 请求体：`title`、`content`（可支持全量更新，MVP 阶段不要求支持部分字段更新）
- 成功响应：返回更新后的文章对象
- 失败响应：文章不存在时返回 404

#### 3.2.5 删除文章

- 方法与路径：`DELETE /articles/{id}`
- 成功响应：返回删除成功提示，或返回状态码 204
- 失败响应：文章不存在时返回 404

---

### 3.3 非功能性需求

- 项目使用 SQLite 作为数据库，数据库文件保存在项目本地目录
- FastAPI 启动后自动生成 Swagger 文档（`/docs`）和 Redoc 文档（`/redoc`）
- 所有接口的请求与响应均使用 Pydantic 模型定义，禁止直接暴露 SQLAlchemy 模型
- 项目可以在本地通过 `uvicorn` 直接启动，不依赖外部服务

---

## 4. 项目结构要求

MVP 阶段项目结构应保持最小化，符合 00 文档中定义的结构：

```text
insight_blog/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── schemas.py
├── tests/
├── docs/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

说明：

- `main.py`：FastAPI 应用入口，定义路由
- `database.py`：数据库连接与会话管理
- `models.py`：SQLAlchemy 模型定义
- `schemas.py`：Pydantic 请求与响应模型
- `tests/`：MVP 阶段可为空目录或仅做手动测试记录，不强制要求自动化测试代码
- 本阶段不引入 `api/`、`core/`、`services/`、`repositories/` 等目录，这些目录将在 V0.4 阶段按需拆分

---

## 5. 技术栈

与 00 文档保持一致：

- Python 3.12
- FastAPI
- Uvicorn
- Pydantic V2
- SQLAlchemy 2.0
- SQLite

---

## 6. 验收标准

### 6.1 功能验收

- [ ] 项目可以通过 `uvicorn app.main:app --reload` 正常启动
- [ ] 访问 `/docs` 可以正常打开 Swagger 文档
- [ ] 可以通过 Swagger 成功创建一篇文章
- [ ] 可以通过 Swagger 查询文章列表，能看到已创建的文章
- [ ] 可以通过 Swagger 查询单篇文章详情
- [ ] 可以通过 Swagger 修改已有文章，并确认修改生效
- [ ] 可以通过 Swagger 删除文章，并确认删除生效
- [ ] 查询不存在的文章 ID 时返回 404，而不是服务器错误
- [ ] 创建文章时缺少必填字段会返回参数校验错误，而不是服务器错误

### 6.2 工程验收

- [ ] 项目目录结构与本文档第 4 节一致
- [ ] `requirements.txt` 中列出的依赖版本明确，可以通过 `pip install -r requirements.txt` 完整安装
- [ ] SQLite 数据库文件可以正常生成，重启项目后数据不丢失
- [ ] `.gitignore` 中已排除数据库文件、虚拟环境目录、`.env` 等不应提交的内容
- [ ] `README.md` 中包含项目简介和本地启动步骤

### 6.3 演示验收

MVP 阶段的最小演示流程：

1. 启动项目（`uvicorn app.main:app --reload`）
2. 打开 Swagger 文档（`/docs`）
3. 调用创建文章接口，创建至少 2 篇文章
4. 调用文章列表接口，确认返回刚创建的文章
5. 调用文章详情接口，确认可以按 `id` 查到对应文章
6. 调用修改文章接口，确认标题或内容被成功更新
7. 调用删除文章接口，再次查询确认文章已被删除

以上流程全部走通，即视为 MVP 阶段验收通过。

---

## 7. 与下一阶段的衔接

MVP 完成后，进入 00 文档中定义的 **V0.2：完善文章业务** 阶段，将在现有 Article 模型基础上，逐步增加：

- 分页
- 草稿和发布状态
- 分类
- 标签
- 标题搜索
- 发布时间
- Slug
- 数据库索引

在 V0.2 开始之前，必须确保本文档第 6 节的所有验收项均已通过，避免在不稳定的基础上继续叠加功能。
