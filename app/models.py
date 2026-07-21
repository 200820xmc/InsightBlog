# 创建文章数据模型

from datetime import date, datetime  # 导入日期时间类
from enum import Enum as PythonEnum
from sqlalchemy import Boolean, Column, Date, DateTime, Enum, ForeignKey, String, Table, Text, UniqueConstraint, func, true  # 从sqlalchemy导入各种数据类型和函数
from sqlalchemy.orm import Mapped, mapped_column, relationship  # 从sqlalchemy.orm导入类型映射和列映射

from app.database import Base  # 从应用数据库模块导入Base类

# 草稿和发布状态
class ArticleStatus(str, PythonEnum):
    DRAFT = "draft"
    PUBLISHED = "published"


# 文章和标签的多对多关联表
article_tags = Table(
    "article_tags",
    Base.metadata,
    Column(
        "article_id",
        ForeignKey("articles.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "tag_id",
        ForeignKey("tags.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


# 文章分类：一个分类可以包含多篇文章
class Category(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
    )
    slug: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        index=True,
        nullable=False,
    )

    articles: Mapped[list["Article"]] = relationship(
        back_populates="category",
    )


# 文章标签：一个标签可以关联多篇文章
class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
    )
    slug: Mapped[str] = mapped_column(
        String(120),
        unique=True,
        index=True,
        nullable=False,
    )

    articles: Mapped[list["Article"]] = relationship(
        secondary=article_tags,
        back_populates="tags",
    )


# 定义Article类，继承自Base，用于创建数据库表，文章信息
class Article(Base):  
    __tablename__ = "articles"  # 指定数据库表名为"articles"

    id: Mapped[int] = mapped_column(primary_key=True)  # 定义id列，类型为整数，为主键
    title: Mapped[str] = mapped_column(String(200), nullable = False)  # 定义title列，类型为字符串，最大长度200，不可为空
    
    # 文章URL友好标识，用于生成文章访问链接
    slug: Mapped[str] = mapped_column(
        String(220),        # 字符串类型，最大长度220
        unique=True,        # 唯一约束，保证每篇文章有独立URL
        index=True,         # 创建索引，加速按slug查询
        nullable=False,     # 不可为空，每篇文章必须有slug
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # 创建时间
    created_at: Mapped[datetime] = mapped_column(  # 定义created_at列，类型为日期时间
        DateTime,
        server_default=func.now(),  # 设置默认值为当前时间
        nullable=False  # 不可为空
    )

    # 定义一个名为updated_at的列，类型为datetime
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,  # 列的数据类型为 DateTime
        server_default=func.now(),  # 设置服务器默认值为当前时间
        onupdate=func.now(),  # 在记录更新时自动设置为当前时间
        nullable=False,  
    )

    # 草稿状态
    status: Mapped[ArticleStatus] = mapped_column(
    Enum(
        ArticleStatus,
        values_callable=lambda enum_class: [
            item.value for item in enum_class
        ],
        native_enum=False,
    ),
    default=ArticleStatus.DRAFT,
    server_default=ArticleStatus.DRAFT.value,
    index=True,
    nullable=False,
    )

    #发布时间
    published_at: Mapped[datetime | None] = mapped_column(
    DateTime(timezone=True),
    nullable=True,
    )

    # 分类可以为空；删除分类时保留文章并将分类置空
    category_id: Mapped[int | None] = mapped_column(
        ForeignKey("categories.id", ondelete="SET NULL"),
        index=True,
        nullable=True,
    )
    category: Mapped[Category | None] = relationship(
        back_populates="articles",
    )
    tags: Mapped[list[Tag]] = relationship(
        secondary=article_tags,
        back_populates="articles",
    )


class ArticleView(Base):
    """同一访客每天访问同一文章只记录一次。"""

    __tablename__ = "article_views"
    __table_args__ = (
        UniqueConstraint(
            "article_id",
            "visitor_hash",
            "view_date",
            name="uq_article_view_daily",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    article_id: Mapped[int] = mapped_column(
        ForeignKey("articles.id", ondelete="CASCADE"),
        index=True,
    )
    visitor_hash: Mapped[str] = mapped_column(String(64), index=True)
    view_date: Mapped[date] = mapped_column(Date, index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class ArticleLike(Base):
    __tablename__ = "article_likes"
    __table_args__ = (
        UniqueConstraint("article_id", "visitor_hash", name="uq_article_like"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    article_id: Mapped[int] = mapped_column(
        ForeignKey("articles.id", ondelete="CASCADE"),
        index=True,
    )
    visitor_hash: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class Comment(Base):
    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(primary_key=True)
    article_id: Mapped[int] = mapped_column(
        ForeignKey("articles.id", ondelete="CASCADE"),
        index=True,
    )
    visitor_hash: Mapped[str] = mapped_column(String(64), index=True)
    visitor_name: Mapped[str] = mapped_column(String(40), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_visible: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        server_default=true(),
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class CommentLike(Base):
    __tablename__ = "comment_likes"
    __table_args__ = (
        UniqueConstraint("comment_id", "visitor_hash", name="uq_comment_like"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    comment_id: Mapped[int] = mapped_column(
        ForeignKey("comments.id", ondelete="CASCADE"),
        index=True,
    )
    visitor_hash: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
