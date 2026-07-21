from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape
import os
import re
from urllib.parse import quote
from uuid import uuid4

from fastapi import (
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Query,
    Response,
    status,
)
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session, selectinload
from app import models
from app.cache import article_detail_cache, invalidate_content_caches
from app.database import Base, IS_PRODUCTION, engine, get_db
from app.engagement import router as engagement_router
from app.schemas import (
    ArticleCreate,
    ArticleListResponse,
    ArticleNavigationResponse,
    ArticleResponse,
    ArticleUpdate,
    ArchiveArticleResponse,
    CategoryCreate,
    CategoryResponse,
    TagCreate,
    TagResponse,
)
from app.security import require_admin, validate_admin_token

# ArticleResponse 会读取分类和标签；统一批量加载，避免列表序列化时逐篇懒加载。
ARTICLE_RELATION_OPTIONS = (
    selectinload(models.Article.category),
    selectinload(models.Article.tags),
)

# 本地开发保持开箱即用；生产数据库结构只能通过 Alembic 迁移变更。
if not IS_PRODUCTION:
    Base.metadata.create_all(bind=engine)

# 本地开发时读取根目录 .env；生产环境仍可直接注入系统环境变量。
load_dotenv()

# 创建FastAPI应用实例，并设置API的标题和版本号
app = FastAPI(
    title="InsightBlog API",  # API的标题
    version="0.2.5",  # API的版本号
)

# 允许本地 Vue 开发服务器读取公开博客接口。
# 当前博客没有登录功能，因此暂不允许携带认证凭据。
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(engagement_router)

SITE_URL = os.getenv("SITE_URL", "http://localhost:5173").rstrip("/")

# 增加 Slug 生成函数
def make_slug(value: str) -> str:
    slug = value.strip().lower()

    slug = re.sub(
        r"[^\w\s-]",
        "",
        slug,
        flags=re.UNICODE,
    )

    slug = re.sub(
        r"[\s_-]+",
        "-",
        slug,
    )

    slug = slug.strip("-")

    if not slug:
        slug = f"article-{uuid4().hex[:8]}"

    return slug

# 增加唯一Slug生成函数
def create_unique_article_slug(
    db: Session,
    value: str,
    current_article_id: int | None = None,
) -> str:
    base_slug = make_slug(value)
    candidate = base_slug
    number = 2

    while True:
        statement = select(models.Article).where(
            models.Article.slug == candidate
        )

        if current_article_id is not None:
            statement = statement.where(
                models.Article.id != current_article_id
            )

        existing_article = db.scalar(statement)

        if existing_article is None:
            return candidate

        candidate = f"{base_slug}-{number}"
        number += 1


def create_unique_category_slug(
    db: Session,
    value: str,
) -> str:
    base_slug = make_slug(value)
    candidate = base_slug
    number = 2

    while True:
        statement = select(models.Category).where(
            models.Category.slug == candidate
        )
        existing_category = db.scalar(statement)

        if existing_category is None:
            return candidate

        candidate = f"{base_slug}-{number}"
        number += 1


def get_category_or_404(
    db: Session,
    category_id: int | None,
) -> models.Category | None:
    if category_id is None:
        return None

    category = db.get(models.Category, category_id)

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在",
        )

    return category


def create_unique_tag_slug(
    db: Session,
    value: str,
) -> str:
    base_slug = make_slug(value)
    candidate = base_slug
    number = 2

    while True:
        statement = select(models.Tag).where(
            models.Tag.slug == candidate
        )
        existing_tag = db.scalar(statement)

        if existing_tag is None:
            return candidate

        candidate = f"{base_slug}-{number}"
        number += 1


def get_tags_or_404(
    db: Session,
    tag_ids: list[int],
) -> list[models.Tag]:
    unique_tag_ids = list(dict.fromkeys(tag_ids))

    if not unique_tag_ids:
        return []

    statement = select(models.Tag).where(
        models.Tag.id.in_(unique_tag_ids)
    )
    tags = list(db.scalars(statement).all())
    found_tag_ids = {tag.id for tag in tags}
    missing_tag_ids = [
        tag_id
        for tag_id in unique_tag_ids
        if tag_id not in found_tag_ids
    ]

    if missing_tag_ids:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"标签不存在：{missing_tag_ids}",
        )

    return tags


# 定义根路径的路由处理函数，返回欢迎信息
@app.get("/")  # 使用GET方法处理根路径的请求
def read_root():  # 根路径处理函数
    return {"message": "Welcome to InsightBlog"}  # 返回欢迎消息的JSON响应


# 定义健康检查路径的路由处理函数
@app.get("/health")  # 使用GET方法处理/health路径的请求
def health_check(db: Session = Depends(get_db)):
    # 实际访问数据库，让部署平台能发现数据库断连，而不是返回固定结果。
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


# 创建分类
@app.post(
    "/categories",
    response_model=CategoryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    existing_category = db.scalar(
        select(models.Category).where(
            models.Category.name == category_data.name
        )
    )

    if existing_category is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="分类名称已存在",
        )

    category = models.Category(
        name=category_data.name,
        slug=create_unique_category_slug(
            db,
            category_data.slug or category_data.name,
        ),
    )

    db.add(category)
    db.commit()
    db.refresh(category)

    return category


# 获取分类列表
@app.get(
    "/categories",
    response_model=list[CategoryResponse],
)
def list_categories(db: Session = Depends(get_db)):
    statement = select(models.Category).order_by(
        models.Category.name.asc()
    )

    return list(db.scalars(statement).all())


@app.delete("/categories/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    category = db.get(models.Category, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="分类不存在")
    db.delete(category)
    db.commit()
    invalidate_content_caches()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# 创建标签
@app.post(
    "/tags",
    response_model=TagResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_tag(
    tag_data: TagCreate,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    existing_tag = db.scalar(
        select(models.Tag).where(
            models.Tag.name == tag_data.name
        )
    )

    if existing_tag is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="标签名称已存在",
        )

    tag = models.Tag(
        name=tag_data.name,
        slug=create_unique_tag_slug(
            db,
            tag_data.slug or tag_data.name,
        ),
    )

    db.add(tag)
    db.commit()
    db.refresh(tag)

    return tag


# 获取标签列表
@app.get(
    "/tags",
    response_model=list[TagResponse],
)
def list_tags(db: Session = Depends(get_db)):
    statement = select(models.Tag).order_by(
        models.Tag.name.asc()
    )

    return list(db.scalars(statement).all())


@app.delete("/tags/{tag_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_tag(
    tag_id: int,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    tag = db.get(models.Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=404, detail="标签不存在")
    db.delete(tag)
    db.commit()
    invalidate_content_caches()
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# 创建文章
@app.post(  # 使用FastAPI的装饰器定义一个POST请求路由
    '/articles',  # 路由路径为'/articles'
    response_model=ArticleResponse,  # 指定响应的数据模型为ArticleResponse
    status_code= status.HTTP_201_CREATED,  # 设置响应状态码为201（创建成功）
)
def create_article(  # 定义创建文章的函数
    article_data : ArticleCreate,  # 定义参数article_data，类型为ArticleCreate
    db: Session = Depends(get_db),  # 定义数据库会话db，依赖get_db函数获取
    _admin: None = Depends(require_admin),
):
    published_at = None

    if article_data.status == models.ArticleStatus.PUBLISHED:
        published_at = datetime.now(timezone.utc)

    category = get_category_or_404(
        db,
        article_data.category_id,
    )
    tags = get_tags_or_404(
        db,
        article_data.tag_ids,
    )

    article = models.Article(  # 创建Article模型实例
        title = article_data.title,  # 从article_data中获取title赋值给article
        slug=create_unique_article_slug(
            db,
            article_data.slug or article_data.title,
        ),# 如果客户端没有提供 Slug，就会根据标题自动生成。
        content = article_data.content,  # 从article_data中获取content赋值给article
        status=article_data.status, # 设置文章状态为从article_data中获取的状态
        published_at=published_at, # 设置文章发布时间为published_at变量
        category=category,
        tags=tags,
    )

    db.add(article)  # 将article添加到数据库会话
    
    
    db.commit()  # 提交数据库会话
    invalidate_content_caches()
    db.refresh(article)  # 刷新article实例，从数据库中获取最新数据

    return article  # 返回创建的article对象


# 获取全部文章列表
@app.get(
    "/articles",
    response_model=ArticleListResponse,
)
def list_articles(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),

    #关键字搜索
    keyword: str | None = Query(
    default=None,
    max_length=200,
    description="根据文章标题搜索",
    ),

    article_status: models.ArticleStatus = Query(
        default=models.ArticleStatus.PUBLISHED,
        alias="status",
        description="根据文章状态筛选",
    ),

    category_id: int | None = Query(
        default=None,
        ge=1,
        description="根据文章分类筛选",
    ),

    tag_id: int | None = Query(
        default=None,
        ge=1,
        description="根据文章标签筛选",
    ),

    x_admin_token: str | None = Header(default=None, alias="X-Admin-Token"),

    #从数据库获取
    db: Session = Depends(get_db),
):
    filters = []

    # 草稿列表只允许管理端读取；公开请求始终默认只返回已发布文章。
    if article_status != models.ArticleStatus.PUBLISHED:
        validate_admin_token(x_admin_token)

    if keyword:
        cleaned_keyword = keyword.strip()

        if cleaned_keyword:
            filters.append(
                models.Article.title.ilike(
                    f"%{cleaned_keyword}%"
                )
            )

    filters.append(models.Article.status == article_status)

    if category_id is not None:
        filters.append(
            models.Article.category_id == category_id
        )

    if tag_id is not None:
        filters.append(
            models.Article.tags.any(models.Tag.id == tag_id)
        )
    
    total_statement = select(func.count(models.Article.id)).where(*filters)
    total = db.scalar(total_statement) or 0

    offset = (page - 1) * page_size

    statement = (
        select(models.Article)
        .options(*ARTICLE_RELATION_OPTIONS)
        .where(*filters)
        .order_by(models.Article.id.desc())
        .offset(offset)
        .limit(page_size)
    )

    article_models = list(db.scalars(statement).all())
    articles = [
        ArticleResponse.model_validate(article)
        for article in article_models
    ]
    
    pages = (total + page_size - 1) // page_size
    
    return ArticleListResponse(
        items=articles,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@app.get(
    "/archive",
    response_model=list[ArchiveArticleResponse],
)
def get_article_archive(db: Session = Depends(get_db)):
    """返回全部已发布文章的轻量归档数据。"""

    statement = (
        select(models.Article)
        .where(models.Article.status == models.ArticleStatus.PUBLISHED)
        .order_by(
            models.Article.published_at.desc(),
            models.Article.id.desc(),
        )
    )

    return list(db.scalars(statement).all())


@app.get("/random-article", response_model=ArchiveArticleResponse)
def get_random_article(db: Session = Depends(get_db)):
    article = db.scalar(
        select(models.Article)
        .where(models.Article.status == models.ArticleStatus.PUBLISHED)
        .order_by(func.random())
        .limit(1)
    )
    if article is None:
        raise HTTPException(status_code=404, detail="还没有已发布文章")
    return article


def format_rss_date(value: datetime | None) -> str:
    """将数据库时间转换为 RSS 要求的 RFC 2822 格式。"""

    date = value or datetime.now(timezone.utc)
    if date.tzinfo is None:
        date = date.replace(tzinfo=timezone.utc)
    return format_datetime(date, usegmt=True)


@app.get("/sitemap.xml", include_in_schema=False)
def get_sitemap(db: Session = Depends(get_db)):
    """动态生成包含固定页面和已发布文章的站点地图。"""

    articles = list(
        db.scalars(
            select(models.Article)
            .where(models.Article.status == models.ArticleStatus.PUBLISHED)
            .order_by(models.Article.id.desc())
        ).all()
    )
    fixed_paths = ["", "/archives", "/categories", "/tags", "/about"]
    urls = [
        f"<url><loc>{escape(SITE_URL + path)}</loc></url>"
        for path in fixed_paths
    ]

    for article in articles:
        location = f"{SITE_URL}/articles/{quote(article.slug)}"
        last_modified = article.updated_at.date().isoformat()
        urls.append(
            "<url>"
            f"<loc>{escape(location)}</loc>"
            f"<lastmod>{last_modified}</lastmod>"
            "</url>"
        )

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + "".join(urls)
        + "</urlset>"
    )
    return Response(content=xml, media_type="application/xml")


@app.get("/rss.xml", include_in_schema=False)
def get_rss_feed(db: Session = Depends(get_db)):
    """生成最近 20 篇已发布文章的 RSS 2.0 订阅源。"""

    articles = list(
        db.scalars(
            select(models.Article)
            .where(models.Article.status == models.ArticleStatus.PUBLISHED)
            .order_by(models.Article.published_at.desc(), models.Article.id.desc())
            .limit(20)
        ).all()
    )
    items = []

    for article in articles:
        link = f"{SITE_URL}/articles/{quote(article.slug)}"
        summary = re.sub(r"[#>*_`~\[\]()!-]", " ", article.content)
        summary = re.sub(r"\s+", " ", summary).strip()[:200]
        items.append(
            "<item>"
            f"<title>{escape(article.title)}</title>"
            f"<link>{escape(link)}</link>"
            f"<guid>{escape(link)}</guid>"
            f"<pubDate>{format_rss_date(article.published_at)}</pubDate>"
            f"<description>{escape(summary)}</description>"
            "</item>"
        )

    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<rss version=\"2.0\"><channel>"
        "<title>InsightBlog</title>"
        f"<link>{escape(SITE_URL)}</link>"
        "<description>记录技术实践、学习过程与个人思考。</description>"
        '<language>zh-CN</language>'
        + "".join(items)
        + "</channel></rss>"
    )
    return Response(content=xml, media_type="application/rss+xml")

# 修改文章
@app.put('/articles/{article_id}', response_model=ArticleResponse)
def update_article(
    article_id: int,  # 路径参数，表示要更新的文章ID
    article_data: ArticleUpdate,  # 请求体参数，包含要更新的文章数据
    db: Session = Depends(get_db),  # 依赖注入，获取数据库会话
    _admin: None = Depends(require_admin),
):
    # 根据ID从数据库中获取文章
    article = db.get(
        models.Article,
        article_id,
        options=ARTICLE_RELATION_OPTIONS,
    )

    # 检查文章是否存在，如果不存在则抛出404异常
    if article is  None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = '文章不存在',
        )

    category = get_category_or_404(
        db,
        article_data.category_id,
    )
    tags = get_tags_or_404(
        db,
        article_data.tag_ids,
    )
    
    # 更新文章的标题、内容、slug
    article.title = article_data.title

    article.slug = create_unique_article_slug(
    db,
    article_data.slug or article_data.title,
    current_article_id=article.id,
)
    article.content = article_data.content

    if (
    article.status != models.ArticleStatus.PUBLISHED
    and article_data.status == models.ArticleStatus.PUBLISHED
    ):
        article.published_at = datetime.now(timezone.utc)

    if article_data.status == models.ArticleStatus.DRAFT:
        article.published_at = None

    article.status = article_data.status
    article.category = category
    article.tags = tags
    
    # 提交数据库事务并刷新文章对象
    db.commit()
    invalidate_content_caches()
    db.refresh(article)

    # 返回更新后的文章
    return article

# 删除文章
@app.delete(
    "/articles/{article_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_article(
    article_id: int,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    article = db.get(models.Article, article_id)

    if article is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )

    db.delete(article)
    db.commit()
    invalidate_content_caches()

    return Response(status_code=status.HTTP_204_NO_CONTENT)

# 根据id获取文章接口
@app.get("/articles/{article_id}", response_model=ArticleResponse)
def get_article(
    article_id: int,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    article = db.get(
        models.Article,
        article_id,
        options=ARTICLE_RELATION_OPTIONS,
    )

    if article is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )

    return article

# 根据Slug获取文章
@app.get(
    "/articles/slug/{article_slug}",
    response_model=ArticleResponse,
)
def get_article_by_slug(
    article_slug: str,
    db: Session = Depends(get_db),
):
    def load_article() -> ArticleResponse:
        statement = (
            select(models.Article)
            .options(*ARTICLE_RELATION_OPTIONS)
            .where(
                models.Article.slug == article_slug,
                # 公开详情接口只返回已发布文章，避免通过猜测 Slug 读取草稿。
                models.Article.status == models.ArticleStatus.PUBLISHED,
            )
        )
        article = db.scalar(statement)

        if article is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="文章不存在",
            )
        return ArticleResponse.model_validate(article)

    return article_detail_cache.get_or_create(article_slug, load_article)


@app.get(
    "/articles/{article_id}/neighbors",
    response_model=ArticleNavigationResponse,
)
def get_article_neighbors(
    article_id: int,
    db: Session = Depends(get_db),
):
    """获取一篇已发布文章前后的相邻文章。"""

    current = db.scalar(
        select(models.Article)
        .options(*ARTICLE_RELATION_OPTIONS)
        .where(
            models.Article.id == article_id,
            models.Article.status == models.ArticleStatus.PUBLISHED,
        )
    )

    if current is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在或尚未发布",
        )

    previous = db.scalar(
        select(models.Article)
        .options(*ARTICLE_RELATION_OPTIONS)
        .where(
            models.Article.status == models.ArticleStatus.PUBLISHED,
            models.Article.id < article_id,
        )
        .order_by(models.Article.id.desc())
        .limit(1)
    )
    next_article = db.scalar(
        select(models.Article)
        .options(*ARTICLE_RELATION_OPTIONS)
        .where(
            models.Article.status == models.ArticleStatus.PUBLISHED,
            models.Article.id > article_id,
        )
        .order_by(models.Article.id.asc())
        .limit(1)
    )

    return ArticleNavigationResponse(
        previous=ArticleResponse.model_validate(previous) if previous else None,
        next=ArticleResponse.model_validate(next_article) if next_article else None,
    )

# 发布文章的接口
@app.patch(
    "/articles/{article_id}/publish",
    response_model=ArticleResponse,
)
def publish_article(
    article_id: int,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    article = db.get(models.Article, article_id)

    if article is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )

    article.status = models.ArticleStatus.PUBLISHED

    if article.published_at is None:
        article.published_at = datetime.now(timezone.utc)

    db.commit()
    invalidate_content_caches()
    db.refresh(article)

    return article

# 取消发布的接口
@app.patch(
    "/articles/{article_id}/unpublish",
    response_model=ArticleResponse,
)
def unpublish_article(
    article_id: int,
    db: Session = Depends(get_db),
    _admin: None = Depends(require_admin),
):
    article = db.get(models.Article, article_id)

    if article is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )

    article.status = models.ArticleStatus.DRAFT
    article.published_at = None

    db.commit()
    invalidate_content_caches()
    db.refresh(article)

    return article
