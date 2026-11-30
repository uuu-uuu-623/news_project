from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config.lifespan import lifespan
from routers import register_routes


app = FastAPI(lifespan=lifespan)

# 注册所有路由
register_routes(app)

# 解决跨域问题
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True, # 允许携带cookie
    allow_methods=["*"],
    allow_headers=["*"],
)