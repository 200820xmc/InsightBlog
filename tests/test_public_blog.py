from collections.abc import Generator
from urllib.parse import quote

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.cache import analytics_cache, article_detail_cache
from app.main import app
from app.security import ADMIN_TOKEN

ADMIN_HEADERS = {"X-Admin-Token": ADMIN_TOKEN}
VISITOR_ID = "a" * 64

@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    """每个测试使用独立的内存数据库，不接触开发数据。"""

    analytics_cache.clear()
    article_detail_cache.clear()

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
    )
    Base.metadata.create_all(bind=engine)

    def override_get_db() -> Generator[Session, None, None]:
        database = testing_session()
        try:
            yield database
        finally:
            database.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    analytics_cache.clear()
    article_detail_cache.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def create_article(
    client: TestClient,
    title: str,
    status: str = "published",
) -> dict:
    response = client.post(
        "/articles",
        headers=ADMIN_HEADERS,
        json={
            "title": title,
            "content": f"## {title}\n\n测试正文",
            "status": status,
            "tag_ids": [],
        },
    )
    assert response.status_code == 201
    return response.json()


def test_public_outputs_hide_drafts(client: TestClient) -> None:
    published = create_article(client, "公开文章")
    draft = create_article(client, "私密草稿", status="draft")

    assert client.get(f"/articles/slug/{published['slug']}").status_code == 200
    assert client.get(f"/articles/slug/{draft['slug']}").status_code == 404

    archive = client.get("/archive")
    assert archive.status_code == 200
    assert [item["title"] for item in archive.json()] == ["公开文章"]

    sitemap = client.get("/sitemap.xml").text
    rss = client.get("/rss.xml").text
    assert quote(published["slug"]) in sitemap
    assert quote(draft["slug"]) not in sitemap
    assert "公开文章" in rss
    assert "私密草稿" not in rss


def test_article_neighbors_only_include_published_articles(
    client: TestClient,
) -> None:
    older = create_article(client, "较早文章")
    create_article(client, "中间草稿", status="draft")
    current = create_article(client, "当前文章")
    newer = create_article(client, "较新文章")

    response = client.get(f"/articles/{current['id']}/neighbors")

    assert response.status_code == 200
    payload = response.json()
    assert payload["previous"]["id"] == older["id"]
    assert payload["next"]["id"] == newer["id"]


def test_engagement_and_admin_analytics(client: TestClient) -> None:
    article = create_article(client, "互动测试")

    first_view = client.post(
        f"/articles/{article['id']}/view",
        json={"visitor_id": VISITOR_ID},
    )
    duplicate_view = client.post(
        f"/articles/{article['id']}/view",
        json={"visitor_id": VISITOR_ID},
    )
    assert first_view.status_code == 200
    assert duplicate_view.json()["view_count"] == 1

    liked = client.post(
        f"/articles/{article['id']}/like",
        json={"visitor_id": VISITOR_ID},
    )
    assert liked.json()["liked"] is True
    assert liked.json()["like_count"] == 1

    comment = client.post(
        f"/articles/{article['id']}/comments",
        json={"visitor_id": VISITOR_ID, "content": "写得很好"},
    )
    assert comment.status_code == 201
    assert comment.json()["visitor_name"]

    comment_like = client.post(
        f"/comments/{comment.json()['id']}/like",
        json={"visitor_id": VISITOR_ID},
    )
    assert comment_like.json()["like_count"] == 1

    unauthorized = client.get("/admin/analytics")
    analytics = client.get("/admin/analytics", headers=ADMIN_HEADERS)
    assert unauthorized.status_code == 401
    assert analytics.status_code == 200
    analytics_payload = analytics.json()
    assert analytics_payload["summary"] == {
        "total_views": 1,
        "today_views": 1,
        "unique_visitors": 1,
        "total_likes": 1,
        "total_comments": 1,
    }
    assert analytics_payload["popular_articles"][0] == {
        "id": article["id"],
        "title": article["title"],
        "slug": article["slug"],
        "views": 1,
        "likes": 1,
        "comments": 1,
    }
    assert analytics_payload["recent_comments"][0]["like_count"] == 1
