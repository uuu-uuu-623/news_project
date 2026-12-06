from fastapi import FastAPI
from .news import router as news_router
from .users import router as users_router
from .collect import router as collect_router
from .history import router as history_router

# 在main中调用该函数 注册所有路由
def register_routes(app: FastAPI):
    """集中注册所有业务路由"""
    app.include_router(news_router)
    app.include_router(users_router)
    app.include_router(collect_router)
    app.include_router(history_router)
