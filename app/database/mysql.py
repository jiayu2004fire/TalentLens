
from typing import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import MYSQL_CONFIG


# =========================
# 1. 检查数据库配置
# =========================

required_fields = ["host", "user", "password", "database"]

missing_fields = [
    field
    for field in required_fields
    if MYSQL_CONFIG.get(field) is None
]

if missing_fields:
    raise ValueError(
        f"MySQL 配置缺失，请检查 .env 文件：{missing_fields}"
    )


# =========================
# 2. 创建数据库连接地址
# =========================

DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=MYSQL_CONFIG["user"],
    password=MYSQL_CONFIG["password"],
    host=MYSQL_CONFIG["host"],
    port=MYSQL_CONFIG["port"],
    database=MYSQL_CONFIG["database"],
    query={
        "charset": MYSQL_CONFIG.get("charset", "utf8mb4")
    }
)


# =========================
# 3. 创建数据库引擎
# =========================

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=3600,
    echo=False
)


# =========================
# 4. 创建数据库会话工厂
# =========================

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False
)


# =========================
# 5. 获取数据库会话
# =========================

def get_db() -> Generator[Session, None, None]:
    """
    创建数据库会话。
    使用完成后自动关闭会话。
    """
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# =========================
# 6. 测试数据库连接
# =========================

def test_connection() -> dict:
    """
    测试 MySQL 是否连接成功，
    并返回当前数据库名称和 MySQL 版本。
    """
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text(
                    """
                    SELECT
                        DATABASE() AS database_name,
                        VERSION() AS mysql_version
                    """
                )
            ).mappings().one()

            return dict(result)

    except SQLAlchemyError as exc:
        raise RuntimeError(
            f"MySQL 数据库连接失败：{exc}"
        ) from exc
