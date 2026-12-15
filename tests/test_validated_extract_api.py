
from app.services.validated_extract_service import (
    extract_and_validate_resume_info
)


if __name__ == "__main__":

    resume_text = """
    张三，男，1998年出生。

    毕业于北京大学，计算机科学与技术专业，2020年毕业。

    熟悉 Python、MySQL。

    2022.03-2024.06 在某科技公司担任 Python 开发工程师，
    负责后端接口开发。

    参与企业人才知识库项目，使用 Python 和 DeepSeek。
    """

    try:
        # 调用 DeepSeek 提取，并使用 Pydantic 校验
        resume = extract_and_validate_resume_info(resume_text)

        print("简历结构化提取与校验成功！")

        print("-" * 40)

        # 输出 Pydantic 模型对象
        print(resume)

        print("-" * 40)

        # 转换成 Python 字典
        resume_dict = resume.model_dump()

        print("转换后的 Python 字典：")
        print(resume_dict)

        print("-" * 40)

        # 输出 JSON 字符串
        print("JSON 格式：")
        print(resume.model_dump_json(indent=2))

    except Exception as e:
        print("简历提取或校验失败：", type(e).__name__, e)
