
from fastapi import FastAPI

from app.api.health import router as health_router
from app.api.chat import router as chat_router
from app.api.database import router as database_router


# 创建 FastAPI 应用
app = FastAPI(
    title="TalentLens 人才智能检索系统",
    description="基于 AI Agent 的企业级智能人才库检索系统",
    version="1.0.0"
)


# 注册健康检查接口
app.include_router(
    health_router,
    prefix="/api"
)


# 注册聊天接口
app.include_router(
    chat_router,
    prefix="/api"
)

# 注册 MySQL 数据库测试接口
app.include_router(
    database_router,
    prefix="/api"
)

# 项目根路径
@app.get("/")
def root():
    return {
        "message": "欢迎使用 TalentLens 人才智能检索系统"
    }
