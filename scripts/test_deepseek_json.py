
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from app.services.llm_service import (
    chat_completion,
    parse_json_response
)


def main():
    system_prompt = """
你是 TalentLens 项目的专业人才信息提取助手。

请从用户提供的简历描述中提取信息，
只返回 JSON 对象，不要输出 Markdown 或额外解释。

必须包含以下字段：
{
    "name": "候选人姓名",
    "work_years": 0,
    "skills": [],
    "education": "学历"
}

要求：
1. work_years 必须是数字。
2. skills 必须是字符串列表。
3. 如果没有提取到某个字段，使用合理的空值。
4. 不要编造简历中不存在的信息。
"""

    resume_text = """
候选人：张三
本科毕业于计算机科学与技术专业。
拥有5年Python开发经验。
熟悉Python、FastAPI、MySQL和Redis。
曾参与企业内部人才管理系统开发。
"""

    try:
        # 第一步：调用模型，获取 JSON 字符串
        content = chat_completion(
            prompt=resume_text,
            system_prompt=system_prompt,
            temperature=0.2,
            max_tokens=1000,
            json_mode=True
        )

        print("\n========== 模型原始 JSON 内容 ==========")
        print(content)

        # 第二步：解析 JSON 字符串
        data = parse_json_response(content)

        print("\n========== Python 字典 ==========")
        print(data)

        # 第三步：按字段读取
        print("\n========== 人才信息提取结果 ==========")
        print(f"姓名：{data.get('name')}")
        print(f"工作年限：{data.get('work_years')}")
        print(f"技能：{data.get('skills')}")
        print(f"学历：{data.get('education')}")

        print("\n========== JSON 测试成功 ==========")

    except Exception as e:
        print("\n========== JSON 测试失败 ==========")
        print(f"错误类型：{type(e).__name__}")
        print(f"错误信息：{e}")


if __name__ == "__main__":
    main()
