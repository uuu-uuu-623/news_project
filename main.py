from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config.lifespan import lifespan
from routers import register_routes
from utils.exception_handler import register_exception_handler

app = FastAPI(lifespan=lifespan)

# 注册所有路由
register_routes(app)

# 注册全局异常处理器
register_exception_handler(app)

# 解决跨域问题
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True, # 允许携带cookie
    allow_methods=["*"],
    allow_headers=["*"],
)

