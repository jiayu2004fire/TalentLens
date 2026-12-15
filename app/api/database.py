
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.database.mysql import get_db


# 创建数据库路由对象
router = APIRouter()


@router.get("/database/test")
def test_database(db: Session = Depends(get_db)):
    """
    测试 FastAPI 是否能够通过依赖注入连接 MySQL。
    """

    try:
        result = db.execute(
            text(
                """
                SELECT
                    DATABASE() AS database_name,
                    VERSION() AS mysql_version
                """
            )
        ).mappings().one()

        return {
            "code": 200,
            "message": "MySQL connection successful",
            "data": dict(result)
        }

    except SQLAlchemyError as exc:
        raise HTTPException(
            status_code=500,
            detail=f"MySQL query failed: {exc}"
        ) from exc
