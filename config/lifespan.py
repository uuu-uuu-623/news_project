from contextlib import asynccontextmanager
from fastapi import FastAPI
from config.db_conf import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 不能删除该形参，否则运行时报错
    # 仅验证连接池可达性，不执行迁移
    try:
        async with engine.connect():
            print("数据库连接池校验")
    except Exception as e:
        print(f"error: 数据库在开始连接时出错: {e}")
        raise

    yield

    try:
        await engine.dispose()
        print("数据库连接池已释放")
    except Exception as e:
        print(f" 数据库关闭时出错: {e}")