import json
from database.mysql_db import get_connection

def save_candidate(candidate_id, info, resume_text, resume_hash):
    """
    将提取到的候选人信息保存到数据库。
    如果 candidate_id 或 resume_hash 已存在，则更新原有记录（依赖数据库的唯一索引）。
    
    参数:
        candidate_id: 候选人的唯一标识
        info: 大模型提取出来的结构化字典数据
        resume_text: 原始简历文本
        resume_hash: 简历文本的哈希值（用于去重）
    """
    # 获取数据库连接
    # conn=get_connection()

    # try:
    #     # 使用 with 语句创建游标，确保操作完成后游标自动关闭
    #     with conn.cursor() as cursor:
    #         # 编写 SQL 语句
    #         sql="""
    #         INSERT INTO candidates(
    #         candidate_id,
    #         name,
    #         gender,
    #         birth_date,
    #         phone,
    #         email,
    #         school,
    #         major,
    #         graduation_time,
    #         skills,
    #         work_experience,
    #         projects,
    #         other_information,
    #         resume_text,
    #         resume_hash
    #         )
    #         """




