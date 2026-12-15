
from pydantic import ValidationError

from app.services.extract_service import extract_resume_info
from app.schemas.resume import ResumeInfo


def extract_and_validate_resume_info(resume_text: str) -> ResumeInfo:
    """
    提取并校验简历信息。

    参数：
        resume_text: 已清洗的简历文本。

    返回：
        ResumeInfo: 通过 Pydantic 校验的简历对象。

    异常：
        ValueError: 简历文本无效，或 JSON 解析失败。
        ValidationError: 大模型提取的数据不符合模型结构。
        RuntimeError: 大模型调用失败。
    """

    # 第一步：检查输入
    if not isinstance(resume_text, str) or not resume_text.strip():
        raise ValueError("简历文本不能为空，且必须是字符串")

    # 第二步：调用已有的大模型提取服务
    resume_data = extract_resume_info(resume_text)

    # 第三步：检查提取结果是否为字典
    if not isinstance(resume_data, dict):
        raise ValueError("大模型提取结果必须是 Python 字典")

    # 第四步：使用 Pydantic 校验并创建模型对象
    # 接收一个 Python 字典，然后按照 ResumeInfo 中定义的字段和类型进行校验。
    try:
        resume_info = ResumeInfo.model_validate(resume_data)

    except ValidationError as e:
        print("简历数据校验失败：")
        print(e)

        raise

    # 第五步：返回校验通过的模型对象
    return resume_info
