import json

from app.services.llm_service import chat_with_deepseek


def extract_resume_info(resume_text):
    """接收简历纯文本，调用大模型将其结构化为字典（JSON）
    参数 resume_text：从 PDF 中提取出的未经处理的简历字符串。
    """
    #=============系统提示词===============
    system_prompt = """
你是一名专业的人力资源简历信息提取助手。
你的任务是从用户提供的简历文本中提取人才信息。

必须遵守以下规则：
1. 只能提取简历中明确出现的信息。
2. 不允许根据常识推测候选人的个人信息。
3. 没有明确出现的信息统一填写 null。
4. skills 必须是字符串数组。
5. projects 必须是对象数组。
6. responsibilities 必须是字符串数组。
7. technologies 必须是字符串数组。
8. 不得将不同候选人的信息混合。
9. 只返回合法 JSON，不要输出 Markdown 代码块。
10. 对电话、邮箱等敏感信息，仅在确有业务授权时提取和保存。

返回结构如下：
{
    "name": null,
    "gender": null,
    "birth_date": null,
    "phone": null,
    "email": null,
    "school": null,
    "major": null,
    "graduation_time": null,
    "skills": [],
    "work_experience": [],
    "projects": [],
    "other_information": []
}

work_experience 每一项包含：
{
    "company": null,
    "position": null,
    "start_time": null,
    "end_time": null,
    "description": null
}

projects 每一项包含：
{
    "project_name": null,
    "project_time": null,
    "description": null,
    "responsibilities": [],
    "technologies": []
}
"""

    #================用户提示词=============
    user_prompt = f"""
    请提取以下简历中的人才信息：
    {resume_text}
    """
    # messages：对话上下文列表，包含 system（定义角色和规则）和 user（具体任务）两部分
    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    # 调用底层大模型，返回一串 JSON 格式的文本
    result = chat_with_deepseek(messages)

    # 将大模型返回的 JSON 字符串转换为 Python 字典
    try:
        info = json.loads(result)
        return info

     # 若大模型返回了非标准 JSON（如包含 Markdown 标记），打印原文本并抛出异常
    except json.JSONDecodeError:
        print("大模型返回的内容不是合法 JSON：", result)
        raise ValueError("简历结构化提取失败")