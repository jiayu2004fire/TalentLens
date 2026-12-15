
from pydantic import ValidationError

from app.schemas.resume import ResumeInfo


def test_valid_resume():
    """测试正常简历数据"""

    data = {
        "name": "张三",
        "gender": "男",
        "school": "北京大学",
        "skills": ["Python", "MySQL"],
        "work_experience": [
            {
                "company": "某科技公司",
                "position": "Python开发工程师",
                "start_time": "2022.03",
                "end_time": "2024.06",
                "description": "负责后端接口开发"
            }
        ],
        "projects": [
            {
                "project_name": "人才知识库项目",
                "project_time": "2024",
                "description": "构建企业人才知识库",
                "responsibilities": ["负责简历解析"],
                "technologies": ["Python", "DeepSeek"]
            }
        ]
    }

    resume = ResumeInfo.model_validate(data)

    assert resume.name == "张三"
    assert resume.skills == ["Python", "MySQL"]
    assert resume.work_experience[0].company == "某科技公司"

    print("正常简历数据测试通过")


def test_missing_optional_fields():
    """测试缺失字段"""

    data = {
        "name": "李四"
    }

    resume = ResumeInfo.model_validate(data)

    assert resume.name == "李四"
    assert resume.gender is None
    assert resume.skills == []
    assert resume.work_experience == []

    print("缺失字段测试通过")


def test_invalid_skills_type():
    """测试技能字段类型错误"""

    data = {
        "name": "王五",
        "skills": "Python"
    }

    try:
        ResumeInfo.model_validate(data)

    except ValidationError:
        print("错误字段类型检查通过")

    else:
        raise AssertionError("skills 为字符串时应该校验失败")


def test_invalid_nested_data():
    """测试嵌套工作经历中的字段类型错误"""

    data = {
        "name": "赵六",
        "work_experience": [
            {
                "company": "某科技公司",
                "responsibilities": "负责接口开发"
            }
        ]
    }

    # 注意：当前 WorkExperience 模型没有 responsibilities 字段，
    # extra='allow' 会保留它，不会检查它的内部类型。
    # 因此这里故意测试已定义的 position 字段。
    data["work_experience"][0]["position"] = 123

    try:
        ResumeInfo.model_validate(data)

    except ValidationError:
        print("嵌套字段类型检查通过")

    else:
        raise AssertionError("position 为数字时应该校验失败")


def test_extra_field_preserved():
    """测试额外字段不会被直接丢弃"""

    data = {
        "name": "孙七",
        "certificates": ["PMP"]
    }

    resume = ResumeInfo.model_validate(data)

    assert resume.name == "孙七"
    assert resume.certificates == ["PMP"]

    print("额外字段保留测试通过")


if __name__ == "__main__":
    test_valid_resume()
    test_missing_optional_fields()
    test_invalid_skills_type()
    test_invalid_nested_data()
    test_extra_field_preserved()

    print("全部 Pydantic 模型测试完成")
