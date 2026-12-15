
from unittest.mock import patch

from app.ingestion.llm_cleaner import clean_resume_with_llm


def test_clean_resume_success():
    """测试正常清洗"""

    fake_result = "熟悉 Python 开发，掌握 MySQL 数据库。"

    with patch(
        "app.ingestion.llm_cleaner.chat_with_deepseek",
        return_value=fake_result
    ) as mock_llm:

        result = clean_resume_with_llm(
            "熟悉python开发，掌握 MYSQL 数据库"
        )

        assert result == fake_result
        assert mock_llm.called

    print("正常清洗测试通过")


def test_empty_input():
    """测试空输入"""

    try:
        clean_resume_with_llm("   ")
    except ValueError:
        print("空输入检查通过")
    else:
        raise AssertionError("空输入应该抛出 ValueError")


def test_empty_model_result():
    """测试模型返回空内容"""

    with patch(
        "app.ingestion.llm_cleaner.chat_with_deepseek",
        return_value="   "
    ):
        try:
            clean_resume_with_llm("熟悉 Python")
        except RuntimeError:
            print("模型空返回检查通过")
        else:
            raise AssertionError("模型返回空内容时应该抛出 RuntimeError")


if __name__ == "__main__":
    test_clean_resume_success()
    test_empty_input()
    test_empty_model_result()

    print("全部模拟测试完成")
