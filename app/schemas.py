# 定义请求和响应格式

from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field
from app.models import ArticleStatus


class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    slug: str | None = Field(default=None, max_length=120)


class CategoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class TagCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    slug: str | None = Field(default=None, max_length=120)


class TagResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class ArticleCreate(BaseModel):

    # 文章创建模型，用于验证文章创建时的数据格式
    title: str = Field(min_length=1,max_length=200)  # 文章标题，字符串类型，长度限制在1-200个字符之间
    content: str = Field(min_length=1)
    status: ArticleStatus = ArticleStatus.DRAFT
    slug: str | None = Field(
        default=None,
        max_length=220,
    )
    category_id: int | None = None
    tag_ids: list[int] = Field(default_factory=list)


class ArticleResponse(BaseModel):
    # 配置模型，允许从属性直接创建模型实例
    model_config = ConfigDict(from_attributes= True)

    # 文章ID，标题，内容，创建时间
    id: int
    title: str
    content: str
    created_at: datetime
    updated_at: datetime
    status: ArticleStatus # 文章状态，使用ArticleStatus枚举类型表示
    published_at: datetime | None   # 文章发布时间，datetime类型或None（表示未发布）
    slug: str
    category: CategoryResponse | None
    tags: list[TagResponse]

# 文章修改模型
class ArticleUpdate(BaseModel):
    title: str = Field(min_length=1,max_length=200) 
    content: str = Field(min_length=1)
    status: ArticleStatus = ArticleStatus.DRAFT
    slug: str | None = Field(
    default=None,
    max_length=220,
    )
    category_id: int | None = None
    tag_ids: list[int] = Field(default_factory=list)

class ArticleListResponse(BaseModel):

    """
    文章列表响应模型类，用于封装文章列表的响应数据
    包含文章列表、总数、当前页码、每页大小和总页数等信息
    """
    items: list[ArticleResponse]  # 文章列表，类型为ArticleResponse对象的列表
    total: int  # 文章总数
    page: int  # 当前页码
    page_size: int  # 每页显示的文章数量
    pages: int  # 总页数
