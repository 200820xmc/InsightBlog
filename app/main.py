from fastapi import (
    Depends,
    FastAPI,
    HTTPException,
    Query,
    Response,
    status,
)
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app import models
from app.database import Base, engine, get_db
from app.schemas import (
    ArticleCreate,
    ArticleListResponse,
    ArticleResponse,
    ArticleUpdate,
)
from datetime import datetime, timezone
Base.metadata.create_all(bind=engine)

# 创建FastAPI应用实例，并设置API的标题和版本号
app = FastAPI(
    title="InsightBlog API",  # API的标题
    version="0.1.0",  # API的版本号
)


# 定义根路径的路由处理函数，返回欢迎信息
@app.get("/")  # 使用GET方法处理根路径的请求
def read_root():  # 根路径处理函数
    return {"message": "Welcome to InsightBlog"}  # 返回欢迎消息的JSON响应


# 定义健康检查路径的路由处理函数
@app.get("/health")  # 使用GET方法处理/health路径的请求
def health_check():
    return {"status": "ok"}

# 创建文章
@app.post(  # 使用FastAPI的装饰器定义一个POST请求路由
    '/articles',  # 路由路径为'/articles'
    response_model=ArticleResponse,  # 指定响应的数据模型为ArticleResponse
    status_code= status.HTTP_201_CREATED,  # 设置响应状态码为201（创建成功）
)
def create_article(  # 定义创建文章的函数
    article_data : ArticleCreate,  # 定义参数article_data，类型为ArticleCreate
    db: Session = Depends(get_db),  # 定义数据库会话db，依赖get_db函数获取
):
    published_at = None

    if article_data.status == models.ArticleStatus.PUBLISHED:
        published_at = datetime.now(timezone.utc)

    article = models.Article(  # 创建Article模型实例
        title = article_data.title,  # 从article_data中获取title赋值给article
        content = article_data.content,  # 从article_data中获取content赋值给article
# 设置文章状态为从article_data中获取的状态
        status=article_data.status,
# 设置文章发布时间为published_at变量
        published_at=published_at,
    )

    db.add(article)  # 将article添加到数据库会话
    
    
    db.commit()  # 提交数据库会话，注意这里缺少括号，应为db.commit()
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

    article_status: models.ArticleStatus | None = Query(
        default=None,
        alias="status",
        description="根据文章状态筛选",
    ),

    #从数据库获取
    db: Session = Depends(get_db),
):
    filters = []

    if keyword:
        cleaned_keyword = keyword.strip()

        if cleaned_keyword:
            filters.append(
                models.Article.title.ilike(
                    f"%{cleaned_keyword}%"
                )
            )

    if article_status is not None:
        filters.append(
            models.Article.status == article_status
        ) 
    
    total_statement = select(func.count(models.Article.id)).where(*filters)
    total = db.scalar(total_statement) or 0

    offset = (page - 1) * page_size

    statement = (
        select(models.Article)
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

# 修改文章
@app.put('/articles/{article_id}', response_model=ArticleResponse)
def update_article(
    article_id: int,  # 路径参数，表示要更新的文章ID
    article_data: ArticleUpdate,  # 请求体参数，包含要更新的文章数据
    db: Session = Depends(get_db),  # 依赖注入，获取数据库会话
):
    # 根据ID从数据库中获取文章
    article = db.get(models.Article, article_id)

    # 检查文章是否存在，如果不存在则抛出404异常
    if article is  None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = '文章不存在',
        )
    
    # 更新文章的标题和内容
    article.title = article_data.title
    article.content = article_data.content

    if (
    article.status != models.ArticleStatus.PUBLISHED
    and article_data.status == models.ArticleStatus.PUBLISHED
    ):
        article.published_at = datetime.now(timezone.utc)

    if article_data.status == models.ArticleStatus.DRAFT:
        article.published_at = None

    article.status = article_data.status
    
    # 提交数据库事务并刷新文章对象
    db.commit()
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
):
    article = db.get(models.Article, article_id)

    if article is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )

    db.delete(article)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)

# 根据id获取文章接口
@app.get("/articles/{article_id}", response_model=ArticleResponse)
def get_article(
    article_id: int,
    db: Session = Depends(get_db),
):
    article = db.get(models.Article, article_id)

    if article is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文章不存在",
        )

    return article

# 发布文章的接口
@app.patch(
    "/articles/{article_id}/publish",
    response_model=ArticleResponse,
)
def publish_article(
    article_id: int,
    db: Session = Depends(get_db),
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
    db.refresh(article)

    return article