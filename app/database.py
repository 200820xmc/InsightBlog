"""数据库连接与 SQLAlchemy 会话配置。"""

import os
from collections.abc import Generator
from typing import Any

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

# 本地开发读取 .env；生产平台直接注入的同名环境变量优先级更高。
load_dotenv()

APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
IS_PRODUCTION = APP_ENV == "production"

_configured_url = os.getenv("DATABASE_URL", "").strip()
if IS_PRODUCTION and not _configured_url:
    raise RuntimeError("生产环境必须设置 DATABASE_URL")

DATABASE_URL = _configured_url or "sqlite:///./insight_blog.db"

# 部分云数据库提供 postgres:// 或 postgresql://，统一改为 psycopg 3 驱动。
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgres://", "postgresql+psycopg://", 1
    )
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = DATABASE_URL.replace(
        "postgresql://", "postgresql+psycopg://", 1
    )


def _positive_int(name: str, default: int) -> int:
    """读取非负整数配置，尽早暴露错误的生产环境变量。"""

    raw_value = os.getenv(name, str(default))
    try:
        value = int(raw_value)
    except ValueError as exc:
        raise RuntimeError(f"{name} 必须是整数") from exc

    if value < 0:
        raise RuntimeError(f"{name} 不能小于 0")
    return value


database_backend = make_url(DATABASE_URL).get_backend_name()
engine_options: dict[str, Any] = {}

if database_backend == "sqlite":
    # FastAPI 的同步请求可能跨线程使用连接，SQLite 开发环境需要关闭该限制。
    engine_options["connect_args"] = {"check_same_thread": False}
else:
    # 连接池配置用于长期运行的生产服务，并在取连接前检查失效连接。
    engine_options.update(
        pool_pre_ping=True,
        pool_size=_positive_int("DB_POOL_SIZE", 5),
        max_overflow=_positive_int("DB_MAX_OVERFLOW", 10),
        pool_recycle=_positive_int("DB_POOL_RECYCLE", 1800),
    )

engine = create_engine(DATABASE_URL, **engine_options)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    """所有 ORM 模型共享的声明式基类。"""


def get_db() -> Generator[Session, None, None]:
    """为一次请求提供数据库会话，并在请求结束后关闭连接。"""

    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
