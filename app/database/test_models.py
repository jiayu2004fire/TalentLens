
from sqlalchemy import inspect

from app.database.mysql import engine
from app.database.models import Base


def test_model_tables():
    """检查 ORM 模型与 MySQL 表是否对应。"""

    inspector = inspect(engine)

    # 获取数据库真实存在的表
    database_tables = set(inspector.get_table_names())

    # 获取 ORM 模型注册的表
    model_tables = set(Base.metadata.tables.keys())

    print("========== 表数量检查 ==========")
    print("数据库表：", sorted(database_tables))
    print("ORM 模型：", sorted(model_tables))

    if database_tables != model_tables:
        print("表名称不一致！")
        print("数据库多出的表：", database_tables - model_tables)
        print("模型多出的表：", model_tables - database_tables)
        return

    print("表名称检查通过！")

    # 逐张表检查字段名称
    print("\n========== 字段检查 ==========")

    for table_name in sorted(model_tables):
        database_columns = {
            column["name"]
            for column in inspector.get_columns(table_name)
        }

        model_columns = set(
            Base.metadata.tables[table_name].columns.keys()
        )

        print(f"\n表名：{table_name}")
        print("数据库字段：", sorted(database_columns))
        print("ORM 字段：", sorted(model_columns))

        if database_columns == model_columns:
            print("字段检查通过！")
        else:
            print("字段不一致！")
            print("数据库多出的字段：", database_columns - model_columns)
            print("模型多出的字段：", model_columns - database_columns)

    # 检查外键
    print("\n========== 外键检查 ==========")

    for table_name in sorted(model_tables):
        foreign_keys = inspector.get_foreign_keys(table_name)

        for fk in foreign_keys:
            print(
                f"{table_name}: "
                f"{fk['constrained_columns']} -> "
                f"{fk['referred_table']}.{fk['referred_columns']}"
            )

    print("\nORM 模型结构检查结束！")


if __name__ == "__main__":
    test_model_tables()
