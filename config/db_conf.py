from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

#  异步 MySQL 连接串格式：mysql+aiomysql://用户:密码@主机:端口/库名?charset=utf8mb4
ASYNC_DATABASE_URL = "mysql+aiomysql://root:root@localhost:3306/news_project_db"

# 创建异步引擎
engine = create_async_engine(
    ASYNC_DATABASE_URL,
    pool_size=10,  # 常驻连接数
    max_overflow=20,  # 峰值额外连接数
    pool_pre_ping=True,  # 防止陈旧连接
    pool_recycle=3600,  # 1小时回收连接，避免 MySQL wait_timeout 断连
)

# 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,  # 指定会话类
    expire_on_commit=False,  # 提交后会话不过期
)


# ORM 模型基类
class Base(DeclarativeBase):
    pass

#  通过依赖注入提供数据库会话
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session  # 注入到路由函数
        except Exception:
            await session.rollback()  # 异常则回滚
            raise
        # async with 退出时自动 close，无需手动 finally