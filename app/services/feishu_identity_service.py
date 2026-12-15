
# app/services/feishu_identity_service.py

"""
飞书用户身份映射服务

将飞书 open_id 映射到 TalentLens 内部 employee_id。

注意：
这里的 open_id 来自飞书事件。
不能让用户通过聊天内容自行指定 employee_id。
"""

from database.db import get_connection


def get_internal_employee_id(open_id: str):
    """
    根据飞书 open_id 获取内部员工 ID。

    返回：
        employee_id：已经绑定的员工
        None：未绑定或已停用
    """

    conn = get_connection()

    try:

        with conn.cursor() as cursor:

            sql = """
                SELECT employee_id
                FROM feishu_user_bindings
                WHERE feishu_open_id = %s
                  AND is_active = 1
                LIMIT 1
            """

            cursor.execute(sql, (open_id,))

            result = cursor.fetchone()

            if not result:
                return None

            return result["employee_id"]

    finally:

        conn.close()
