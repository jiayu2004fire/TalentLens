
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

#只要一个类继承了 BaseModel，就可以使用 Pydantic 提供的数据校验能力。
class WorkExperience(BaseModel):
    """工作经历数据模型"""

    model_config = ConfigDict(extra="allow")

    #Optional不是说这个字段可以随意省略业务规则，而是表示它允许为空。
    company: Optional[str] = Field(
        default=None,
        description="公司名称"
    )

    #Field（字段定义）可以为字段设置默认值、描述、长度限制等信息
    position: Optional[str] = Field(
        default=None,
        description="担任职位"
    )

    start_time: Optional[str] = Field(
        default=None,
        description="开始时间"
    )

    end_time: Optional[str] = Field(
        default=None,
        description="结束时间"
    )

    description: Optional[str] = Field(
        default=None,
        description="工作内容和职责"
    )


class ProjectExperience(BaseModel):
    """项目经历数据模型"""

    #extra="allow":允许保留额外字段。
    model_config = ConfigDict(extra="allow")

    project_name: Optional[str] = Field(
        default=None,
        description="项目名称"
    )

    project_time: Optional[str] = Field(
        default=None,
        description="项目时间"
    )

    description: Optional[str] = Field(
        default=None,
        description="项目描述"
    )

    responsibilities: list[str] = Field(
        default_factory=list,
        description="项目职责"
    )

    technologies: list[str] = Field(
        default_factory=list,
        description="项目使用的技术"
    )


class ResumeInfo(BaseModel):
    """人才简历结构化数据模型"""

    # 允许保留模型提取出的额外字段，避免静默丢失信息
    model_config = ConfigDict(extra="allow")

    # 个人基础信息
    name: Optional[str] = Field(default=None, description="姓名")
    gender: Optional[str] = Field(default=None, description="性别")
    birth_date: Optional[str] = Field(default=None, description="出生年月")
    phone: Optional[str] = Field(default=None, description="联系电话")
    email: Optional[str] = Field(default=None, description="电子邮箱")

    # 教育信息
    school: Optional[str] = Field(default=None, description="毕业学校")
    major: Optional[str] = Field(default=None, description="所学专业")
    graduation_time: Optional[str] = Field(
        default=None,
        description="毕业时间"
    )

    #default_factory（默认值工厂）会在每次创建模型对象时生成一个新的列表，
    # 避免不同简历意外共享同一个列表对象。
    # 技能信息
    skills: list[str] = Field(
        default_factory=list,
        description="技能列表"
    )

    #工作经历不是一个普通字符串，而是由多个 WorkExperience 对象组成的列表。
    # 工作经历
    work_experience: list[WorkExperience] = Field(
        default_factory=list,
        description="工作经历列表"
    )

    # 项目经历
    projects: list[ProjectExperience] = Field(
        default_factory=list,
        description="项目经历列表"
    )

    # 其他信息
    other_information: list[str] = Field(
        default_factory=list,
        description="其他补充信息"
    )
