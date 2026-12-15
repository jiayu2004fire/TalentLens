
from app.ingestion.llm_cleaner import clean_resume_with_llm


if __name__ == "__main__":

    resume_text = """
    张三

    熟悉python开发，掌握 MYSQL 数据库。

    工作经历：
    2022.03-2024.06 XX科技有限公司
    负责后端接口开发。
    """

    try:
        result = clean_resume_with_llm(resume_text)

        print("大模型清洗成功！")
        print("-" * 40)
        print(result)

    except Exception as e:
        print("大模型清洗失败：", e)
