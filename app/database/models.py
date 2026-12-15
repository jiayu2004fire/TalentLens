
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    String,
    Date,
    DateTime,
    Numeric,
    Text,
    Index,
    ForeignKey,
    text,
    FetchedValue,
    Integer,
)

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)

# =====================================================
# 1. 定义 ORM 基类
# =====================================================

class Base(DeclarativeBase):
    """
    所有 ORM 模型的基类。

    后续的 Employee、EducationRecord 等模型
    都需要继承 Base。
    """
    pass


# =====================================================
# 2. 员工主表 employees
# =====================================================

class Employee(Base):
    """
    员工基本信息模型，对应 MySQL employees 表。
    """

    __tablename__ = "employees"

    # 主键
    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    # 员工编号
    employee_no: Mapped[str | None] = mapped_column(
        String(50),
        unique=True
    )

    # 姓名
    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=False
    )

    # 性别
    gender: Mapped[str | None] = mapped_column(
        String(20)
    )

    # 出生日期
    birth_date: Mapped[date | None] = mapped_column(
        Date
    )

    # 手机号
    phone: Mapped[str | None] = mapped_column(
        String(30)
    )

    # 邮箱
    email: Mapped[str | None] = mapped_column(
        String(150)
    )

    # 部门
    department: Mapped[str | None] = mapped_column(
        String(100)
    )

    # 岗位
    position: Mapped[str | None] = mapped_column(
        String(100)
    )

    # 工作年限
    work_years: Mapped[Decimal | None] = mapped_column(
        Numeric(5, 2)
    )

    # 在职状态
    employment_status: Mapped[str | None] = mapped_column(
        String(30),
        server_default=text("'active'")
    )

    # 简历摘要
    resume_summary: Mapped[str | None] = mapped_column(
        Text
    )

    # 创建时间
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )

    # 更新时间
    updated_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP"),
        server_onupdate=FetchedValue()
    )

    # 与数据库中的索引名称保持一致
    __table_args__ = (
        Index("idx_employee_name", "name"),
        Index("idx_department", "department"),
    )

        # 一名员工可以拥有多条教育经历
    education_records: Mapped[list["EducationRecord"]] = relationship(
        back_populates="employee",
        passive_deletes=True
    )

    # 一名员工可以拥有多条工作经历
    work_experiences: Mapped[list["WorkExperience"]] = relationship(
        back_populates="employee",
        passive_deletes=True
    )

    # 一名员工可以拥有多个项目经历
    project_experiences: Mapped[list["ProjectExperience"]] = relationship(
        back_populates="employee",
        passive_deletes=True
    )

    # 一名员工可以拥有多项技能
    skills: Mapped[list["EmployeeSkill"]] = relationship(
        back_populates="employee",
        passive_deletes=True
    )

    # 一名员工可以关联多份简历文件
    resume_documents: Mapped[list["ResumeDocument"]] = relationship(
        back_populates="employee",
        passive_deletes=True
    )



# =====================================================
# 3. 教育经历表 education_records
# =====================================================

class EducationRecord(Base):
    """教育经历模型，对应 education_records 表。"""

    __tablename__ = "education_records"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    employee_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False
    )

    school: Mapped[str | None] = mapped_column(String(200))
    major: Mapped[str | None] = mapped_column(String(200))
    degree: Mapped[str | None] = mapped_column(String(100))
    graduation_date: Mapped[date | None] = mapped_column(Date)

    employee: Mapped["Employee"] = relationship(
        back_populates="education_records"
    )


# =====================================================
# 4. 工作经历表 work_experiences
# =====================================================

class WorkExperience(Base):
    """工作经历模型，对应 work_experiences 表。"""

    __tablename__ = "work_experiences"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    employee_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False
    )

    company: Mapped[str | None] = mapped_column(String(200))
    position: Mapped[str | None] = mapped_column(String(200))
    responsibilities: Mapped[str | None] = mapped_column(Text)
    start_date: Mapped[date | None] = mapped_column(Date)
    end_date: Mapped[date | None] = mapped_column(Date)

    employee: Mapped["Employee"] = relationship(
        back_populates="work_experiences"
    )


# =====================================================
# 5. 项目经历表 project_experiences
# =====================================================

class ProjectExperience(Base):
    """项目经历模型，对应 project_experiences 表。"""

    __tablename__ = "project_experiences"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    employee_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False
    )

    project_name: Mapped[str | None] = mapped_column(String(200))
    description: Mapped[str | None] = mapped_column(Text)
    technologies: Mapped[str | None] = mapped_column(Text)
    responsibilities: Mapped[str | None] = mapped_column(Text)

    employee: Mapped["Employee"] = relationship(
        back_populates="project_experiences"
    )


# =====================================================
# 6. 员工技能表 employee_skills
# =====================================================

class EmployeeSkill(Base):
    """员工技能模型，对应 employee_skills 表。"""

    __tablename__ = "employee_skills"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    employee_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("employees.id", ondelete="CASCADE"),
        nullable=False
    )

    skill_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True
    )

    skill_level: Mapped[str | None] = mapped_column(String(50))

    employee: Mapped["Employee"] = relationship(
        back_populates="skills"
    )


# =====================================================
# 7. 简历文件表 resume_documents
# =====================================================

class ResumeDocument(Base):
    """简历文件模型，对应 resume_documents 表。"""

    __tablename__ = "resume_documents"

    id: Mapped[int] = mapped_column(
        BigInteger,
        primary_key=True,
        autoincrement=True
    )

    employee_id: Mapped[int | None] = mapped_column(
        BigInteger,
        ForeignKey("employees.id", ondelete="SET NULL"),
        nullable=True
    )

    file_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    file_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True
    )

    file_path: Mapped[str | None] = mapped_column(String(500))
    file_type: Mapped[str | None] = mapped_column(String(20))

    version: Mapped[int | None] = mapped_column(
        Integer,
        server_default=text("1")
    )

    status: Mapped[str | None] = mapped_column(
        String(30),
        server_default=text("'pending'")
    )

    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        server_default=text("CURRENT_TIMESTAMP")
    )

    employee: Mapped["Employee | None"] = relationship(
        back_populates="resume_documents"
    )
