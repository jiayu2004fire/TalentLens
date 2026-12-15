from fastapi import APIRouter

# 创建路由对象
router = APIRouter()

@router.get("/health")
def health_check():
    """
    健康检查接口
    用于检查 TalentLens 服务是否正常运行
    """
    return {
        "code": 200,
        "message": "TalentLens 服务运行正常",
        "data": {
            "status": "healthy"
        }
    }