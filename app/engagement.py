from datetime import date, datetime, timedelta, timezone
import hashlib

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import delete, distinct, false, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import models
from app.cache import analytics_cache
from app.database import get_db
from app.schemas import (
    CommentCreate,
    CommentResponse,
    EngagementResponse,
    VisitorAction,
)
from app.security import require_admin

router = APIRouter()

ADJECTIVES = ["安静", "勇敢", "好奇", "温柔", "清醒", "自由", "闪亮", "悠然"]
ANIMALS = ["海豚", "狐狸", "熊猫", "雨燕", "松鼠", "鲸鱼", "山猫", "企鹅"]


def public_article_or_404(db: Session, article_id: int) -> models.Article:
    article = db.scalar(
        select(models.Article).where(
            models.Article.id == article_id,
            models.Article.status == models.ArticleStatus.PUBLISHED,
        )
    )
    if article is None:
        raise HTTPException(status_code=404, detail="文章不存在或尚未发布")
    return article


def visitor_name(visitor_hash: str) -> str:
    """从匿名哈希稳定生成不包含个人信息的访客名称。"""

    digest = hashlib.sha256(visitor_hash.encode("utf-8")).digest()
    adjective = ADJECTIVES[digest[0] % len(ADJECTIVES)]
    animal = ANIMALS[digest[1] % len(ANIMALS)]
    suffix = int.from_bytes(digest[2:4], "big") % 10000
    return f"{adjective}{animal}{suffix:04d}"


def serialize_comment(
    db: Session,
    comment: models.Comment,
    current_visitor: str | None = None,
) -> CommentResponse:
    like_count = db.scalar(
        select(func.count(models.CommentLike.id)).where(
            models.CommentLike.comment_id == comment.id
        )
    ) or 0
    liked = False
    if current_visitor:
        liked = db.scalar(
            select(models.CommentLike.id).where(
                models.CommentLike.comment_id == comment.id,
                models.CommentLike.visitor_hash == current_visitor,
            )
        ) is not None

    return build_comment_response(comment, like_count, liked)


def build_comment_response(
    comment: models.Comment,
    like_count: int,
    liked: bool = False,
) -> CommentResponse:
    """使用已经取得的统计值构造评论响应，避免调用方重复查询。"""

    return CommentResponse(
        id=comment.id,
        article_id=comment.article_id,
        visitor_name=comment.visitor_name,
        content=comment.content,
        created_at=comment.created_at,
        like_count=like_count,
        liked=liked,
    )


def comment_list_statement(current_visitor: str | None = None):
    """构造带点赞总数和当前访客点赞状态的评论查询。"""

    like_counts = (
        select(
            models.CommentLike.comment_id.label("comment_id"),
            func.count(models.CommentLike.id).label("like_count"),
        )
        .group_by(models.CommentLike.comment_id)
        .subquery()
    )
    liked = false()
    if current_visitor:
        liked = (
            select(models.CommentLike.id)
            .where(
                models.CommentLike.comment_id == models.Comment.id,
                models.CommentLike.visitor_hash == current_visitor,
            )
            .exists()
        )

    return (
        select(
            models.Comment,
            func.coalesce(like_counts.c.like_count, 0).label("like_count"),
            liked.label("liked"),
        )
        .outerjoin(
            like_counts,
            like_counts.c.comment_id == models.Comment.id,
        )
    )


@router.post("/articles/{article_id}/view", response_model=EngagementResponse)
def record_article_view(
    article_id: int,
    action: VisitorAction,
    db: Session = Depends(get_db),
):
    public_article_or_404(db, article_id)
    db.add(
        models.ArticleView(
            article_id=article_id,
            visitor_hash=action.visitor_id,
            view_date=date.today(),
        )
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    analytics_cache.clear()
    return get_engagement(article_id, action.visitor_id, db)


@router.get("/articles/{article_id}/engagement", response_model=EngagementResponse)
def get_engagement(
    article_id: int,
    visitor_id: str | None = Query(default=None, pattern=r"^[a-f0-9]{64}$"),
    db: Session = Depends(get_db),
):
    public_article_or_404(db, article_id)
    view_count = db.scalar(select(func.count(models.ArticleView.id)).where(models.ArticleView.article_id == article_id)) or 0
    like_count = db.scalar(select(func.count(models.ArticleLike.id)).where(models.ArticleLike.article_id == article_id)) or 0
    comment_count = db.scalar(select(func.count(models.Comment.id)).where(models.Comment.article_id == article_id, models.Comment.is_visible.is_(True))) or 0
    liked = visitor_id is not None and db.scalar(
        select(models.ArticleLike.id).where(
            models.ArticleLike.article_id == article_id,
            models.ArticleLike.visitor_hash == visitor_id,
        )
    ) is not None
    return EngagementResponse(view_count=view_count, like_count=like_count, comment_count=comment_count, liked=liked)


@router.post("/articles/{article_id}/like", response_model=EngagementResponse)
def like_article(article_id: int, action: VisitorAction, db: Session = Depends(get_db)):
    public_article_or_404(db, article_id)
    db.add(models.ArticleLike(article_id=article_id, visitor_hash=action.visitor_id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    analytics_cache.clear()
    return get_engagement(article_id, action.visitor_id, db)


@router.delete("/articles/{article_id}/like", response_model=EngagementResponse)
def unlike_article(article_id: int, action: VisitorAction, db: Session = Depends(get_db)):
    public_article_or_404(db, article_id)
    db.execute(delete(models.ArticleLike).where(models.ArticleLike.article_id == article_id, models.ArticleLike.visitor_hash == action.visitor_id))
    db.commit()
    analytics_cache.clear()
    return get_engagement(article_id, action.visitor_id, db)


@router.get("/articles/{article_id}/comments", response_model=list[CommentResponse])
def list_comments(
    article_id: int,
    visitor_id: str | None = Query(default=None, pattern=r"^[a-f0-9]{64}$"),
    db: Session = Depends(get_db),
):
    public_article_or_404(db, article_id)
    rows = db.execute(
        comment_list_statement(visitor_id)
        .where(
            models.Comment.article_id == article_id,
            models.Comment.is_visible.is_(True),
        )
        .order_by(models.Comment.id.desc())
    ).all()
    return [
        build_comment_response(comment, like_count, liked)
        for comment, like_count, liked in rows
    ]


@router.post("/articles/{article_id}/comments", response_model=CommentResponse, status_code=201)
def create_comment(article_id: int, payload: CommentCreate, db: Session = Depends(get_db)):
    public_article_or_404(db, article_id)
    comment = models.Comment(
        article_id=article_id,
        visitor_hash=payload.visitor_id,
        visitor_name=visitor_name(payload.visitor_id),
        content=payload.content.strip(),
    )
    db.add(comment)
    db.commit()
    analytics_cache.clear()
    db.refresh(comment)
    return serialize_comment(db, comment, payload.visitor_id)


@router.post("/comments/{comment_id}/like", response_model=CommentResponse)
def like_comment(comment_id: int, action: VisitorAction, db: Session = Depends(get_db)):
    comment = db.get(models.Comment, comment_id)
    if comment is None or not comment.is_visible:
        raise HTTPException(status_code=404, detail="评论不存在")
    db.add(models.CommentLike(comment_id=comment_id, visitor_hash=action.visitor_id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    analytics_cache.clear()
    return serialize_comment(db, comment, action.visitor_id)


@router.delete("/comments/{comment_id}/like", response_model=CommentResponse)
def unlike_comment(comment_id: int, action: VisitorAction, db: Session = Depends(get_db)):
    comment = db.get(models.Comment, comment_id)
    if comment is None or not comment.is_visible:
        raise HTTPException(status_code=404, detail="评论不存在")
    db.execute(delete(models.CommentLike).where(models.CommentLike.comment_id == comment_id, models.CommentLike.visitor_hash == action.visitor_id))
    db.commit()
    analytics_cache.clear()
    return serialize_comment(db, comment, action.visitor_id)


@router.get("/admin/analytics", dependencies=[Depends(require_admin)])
def admin_analytics(days: int = Query(default=14, ge=7, le=90), db: Session = Depends(get_db)):
    return analytics_cache.get_or_create(
        days,
        lambda: build_admin_analytics(days, db),
    )


def build_admin_analytics(days: int, db: Session) -> dict:
    """从数据库构建后台统计快照，供 TTL 缓存按天数复用。"""

    today = date.today()
    start = today - timedelta(days=days - 1)
    total_views = db.scalar(select(func.count(models.ArticleView.id))) or 0
    today_views = db.scalar(select(func.count(models.ArticleView.id)).where(models.ArticleView.view_date == today)) or 0
    unique_visitors = db.scalar(select(func.count(distinct(models.ArticleView.visitor_hash)))) or 0
    total_likes = db.scalar(select(func.count(models.ArticleLike.id))) or 0
    total_comments = db.scalar(select(func.count(models.Comment.id))) or 0

    trend_rows = db.execute(
        select(
            models.ArticleView.view_date,
            func.count(models.ArticleView.id),
            func.count(distinct(models.ArticleView.visitor_hash)),
        )
        .where(models.ArticleView.view_date >= start)
        .group_by(models.ArticleView.view_date)
    ).all()
    trend_map = {row[0]: {"views": row[1], "visitors": row[2]} for row in trend_rows}
    trend = [
        {
            "date": (start + timedelta(days=index)).isoformat(),
            **trend_map.get(start + timedelta(days=index), {"views": 0, "visitors": 0}),
        }
        for index in range(days)
    ]

    # 先分别按文章聚合，再一次 LEFT JOIN。无互动的文章也会以 0 参与排序。
    view_counts = (
        select(
            models.ArticleView.article_id.label("article_id"),
            func.count(models.ArticleView.id).label("view_count"),
        )
        .group_by(models.ArticleView.article_id)
        .subquery()
    )
    article_like_counts = (
        select(
            models.ArticleLike.article_id.label("article_id"),
            func.count(models.ArticleLike.id).label("like_count"),
        )
        .group_by(models.ArticleLike.article_id)
        .subquery()
    )
    article_comment_counts = (
        select(
            models.Comment.article_id.label("article_id"),
            func.count(models.Comment.id).label("comment_count"),
        )
        .group_by(models.Comment.article_id)
        .subquery()
    )

    views = func.coalesce(view_counts.c.view_count, 0)
    likes = func.coalesce(article_like_counts.c.like_count, 0)
    comments = func.coalesce(article_comment_counts.c.comment_count, 0)
    popular_rows = db.execute(
        select(
            models.Article.id,
            models.Article.title,
            models.Article.slug,
            views.label("views"),
            likes.label("likes"),
            comments.label("comments"),
        )
        .outerjoin(
            view_counts,
            view_counts.c.article_id == models.Article.id,
        )
        .outerjoin(
            article_like_counts,
            article_like_counts.c.article_id == models.Article.id,
        )
        .outerjoin(
            article_comment_counts,
            article_comment_counts.c.article_id == models.Article.id,
        )
        .where(models.Article.status == models.ArticleStatus.PUBLISHED)
        .order_by(
            views.desc(),
            likes.desc(),
            comments.desc(),
            models.Article.id.desc(),
        )
        .limit(8)
    ).all()
    popular = [
        {
            "id": row.id,
            "title": row.title,
            "slug": row.slug,
            "views": row.views,
            "likes": row.likes,
            "comments": row.comments,
        }
        for row in popular_rows
    ]

    # 最近评论与点赞数聚合表一次 LEFT JOIN，避免最近 8 条再执行 8 次查询。
    recent_comment_rows = db.execute(
        comment_list_statement()
        .order_by(models.Comment.id.desc())
        .limit(8)
    ).all()
    recent_comments = [
        build_comment_response(comment, like_count, liked)
        for comment, like_count, liked in recent_comment_rows
    ]
    return {
        "summary": {
            "total_views": total_views,
            "today_views": today_views,
            "unique_visitors": unique_visitors,
            "total_likes": total_likes,
            "total_comments": total_comments,
        },
        "trend": trend,
        "popular_articles": popular,
        "recent_comments": recent_comments,
    }


@router.delete("/admin/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(require_admin)])
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = db.get(models.Comment, comment_id)
    if comment is None:
        raise HTTPException(status_code=404, detail="评论不存在")
    db.delete(comment)
    db.commit()
    analytics_cache.clear()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(
    "/admin/comments",
    response_model=list[CommentResponse],
    dependencies=[Depends(require_admin)],
)
def admin_comments(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    rows = db.execute(
        comment_list_statement()
        .order_by(models.Comment.id.desc())
        .limit(limit)
    ).all()
    return [
        build_comment_response(comment, like_count, liked)
        for comment, like_count, liked in rows
    ]
