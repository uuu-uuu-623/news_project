from fastapi import FastAPI
from config.lifespan import lifespan


app = FastAPI(lifespan=lifespan)


@app.get("/")
def read_root():
    return {"message": "FastAPI 配置成功"}