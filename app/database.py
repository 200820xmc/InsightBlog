
# 导入必要的模块
from collections.abc import Generator  # 用于生成器类型注解

from sqlalchemy import create_engine  # 用于创建数据库引擎
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker  # 导入SQLAlchemy ORM相关组件

# 数据库连接URL，使用SQLite数据库，数据库文件名为insight_blog.db
DATABASE_URL = 'sqlite:///./insight_blog.db'

# 创建数据库引擎
# SQLite数据库需要设置check_same_thread=False，允许不同线程使用同一个连接
engine = create_engine(
    DATABASE_URL,
    connect_args={'check_same_thread': False}
)

# 创建会话工厂
# bind: 绑定到数据库引擎
# autoflush: 自动刷新设置为False，需要手动提交更改
# autocommit: 自动提交设置为False，需要手动提交事务
SessionLocal = sessionmaker(
    bind = engine,
    autoflush=False ,
    autocommit = False
)

# 定义一个基础模型类，继承自DeclarativeBase
# 这个类将作为所有其他模型类的基类，提供基本的ORM功能
class Base(DeclarativeBase):
    pass  # 使用pass语句表示基类不需要额外的实现

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()

    