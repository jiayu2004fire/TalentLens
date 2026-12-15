
from unittest.mock import patch

from pydantic import ValidationError

from app.services.validated_extract_service import (
    extract_and_validate_resume_info
)


def test_extract_and_validate_success():
    """测试正常提取和校验"""

    fake_data = {
        "name": "张三",
        "gender": "男",
        "school": "北京大学",
        "skills": ["Python", "MySQL"],
        "work_experience": [
            {
                "company": "某科技公司",
                "position": "Python开发工程师",
                "description": "负责后端接口开发"
            }
        ]
    }

    with patch(
        "app.services.validated_extract_service.extract_resume_info",
        return_value=fake_data
    ):
        result = extract_and_validate_resume_info(
            "张三，毕业于北京大学，熟悉 Python 和 MySQL。"
        )

    assert result.name == "张三"
    assert result.school == "北京大学"
    assert result.skills == ["Python", "MySQL"]

    print("提取与校验成功测试通过")


def test_extract_and_validate_failure():
    """测试错误数据被 Pydantic 拦截"""

    fake_data = {
        "name": "李四",
        "skills": "Python"
    }

    with patch(
        "app.services.validated_extract_service.extract_resume_info",
        return_value=fake_data
    ):
        try:
            extract_and_validate_resume_info("李四，熟悉 Python。")

        except ValidationError:
            print("提取结果校验失败测试通过")

        else:
            raise AssertionError("错误数据应该触发 ValidationError")


if __name__ == "__main__":
    test_extract_and_validate_success()
    test_extract_and_validate_failure()

    print("全部提取服务模拟测试完成")
