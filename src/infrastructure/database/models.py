"""SQLAlchemy ORM models"""

from datetime import datetime
from decimal import Decimal
from typing import List

from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    Boolean,
    Date,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    Index,
    text,
)
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class for all ORM models"""

    pass


class AcademicTermModel(Base):
    """Academic term/semester model"""

    __tablename__ = "academic_terms"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    start_date: Mapped[datetime] = mapped_column(Date, nullable=False)
    end_date: Mapped[datetime] = mapped_column(Date, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # Relationships
    sections: Mapped[List["SectionModel"]] = relationship(
        "SectionModel", back_populates="term", cascade="all, delete-orphan"
    )
    subjects: Mapped[List["SubjectModel"]] = relationship(
        "SubjectModel", back_populates="term", cascade="all, delete-orphan"
    )

    # Constraints
    __table_args__ = (
        CheckConstraint("end_date > start_date", name="check_term_dates"),
        Index(
            "idx_active_term",
            "is_active",
            unique=True,
            sqlite_where=text("is_active = 1"),
            postgresql_where=text("is_active = true"),
        ),
    )


class SectionModel(Base):
    """Section/class model"""

    __tablename__ = "sections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    term_id: Mapped[int] = mapped_column(Integer, ForeignKey("academic_terms.id"), nullable=False)

    # Relationships
    term: Mapped["AcademicTermModel"] = relationship("AcademicTermModel", back_populates="sections")
    students: Mapped[List["StudentModel"]] = relationship(
        "StudentModel", back_populates="section"
    )
    subjects: Mapped[List["SubjectModel"]] = relationship(
        "SubjectModel", back_populates="section"
    )

    # Constraints
    __table_args__ = (
        UniqueConstraint("name", "term_id", name="uq_section_name_term"),
        Index("idx_sections_term", "term_id"),
    )


class StudentModel(Base):
    """Student model"""

    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id_num: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    first_name: Mapped[str] = mapped_column(String(100), nullable=False)
    last_name: Mapped[str] = mapped_column(String(100), nullable=False)
    course: Mapped[str | None] = mapped_column(String(100))
    year_level: Mapped[int | None] = mapped_column(Integer)
    section_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("sections.id"))
    status: Mapped[str] = mapped_column(String(20), default="ACTIVE")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.now, onupdate=datetime.now
    )

    # Relationships
    section: Mapped["SectionModel"] = relationship("SectionModel", back_populates="students")
    grades: Mapped[List["GradeModel"]] = relationship(
        "GradeModel", back_populates="student", cascade="all, delete-orphan"
    )

    # Constraints
    __table_args__ = (
        CheckConstraint("year_level >= 1 AND year_level <= 6", name="check_year_level"),
        CheckConstraint(
            "status IN ('ACTIVE', 'INACTIVE', 'GRADUATED', 'WITHDRAWN')",
            name="check_student_status",
        ),
        Index("idx_students_student_id", "student_id_num"),
        Index("idx_students_section", "section_id"),
        Index("idx_students_name", "last_name", "first_name"),
    )


class SubjectModel(Base):
    """Subject model"""

    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    credits: Mapped[Decimal] = mapped_column(Numeric(3, 1), nullable=False)
    section_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("sections.id"))
    term_id: Mapped[int] = mapped_column(Integer, ForeignKey("academic_terms.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # Relationships
    section: Mapped["SectionModel"] = relationship("SectionModel", back_populates="subjects")
    term: Mapped["AcademicTermModel"] = relationship("AcademicTermModel", back_populates="subjects")
    assessments: Mapped[List["AssessmentModel"]] = relationship(
        "AssessmentModel", back_populates="subject", cascade="all, delete-orphan"
    )
    grades: Mapped[List["GradeModel"]] = relationship(
        "GradeModel", back_populates="subject", cascade="all, delete-orphan"
    )

    # Constraints
    __table_args__ = (
        CheckConstraint("credits > 0 AND credits <= 10.0", name="check_credits"),
        Index("idx_subjects_section", "section_id"),
        Index("idx_subjects_term", "term_id"),
        Index("idx_subjects_code", "code"),
    )


class AssessmentModel(Base):
    """Assessment/component model"""

    __tablename__ = "assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    subject_id: Mapped[int] = mapped_column(Integer, ForeignKey("subjects.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    weight: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    max_score: Mapped[Decimal | None] = mapped_column(Numeric(6, 2))
    assessment_order: Mapped[int | None] = mapped_column(Integer)

    # Relationships
    subject: Mapped["SubjectModel"] = relationship("SubjectModel", back_populates="assessments")
    grades: Mapped[List["GradeModel"]] = relationship(
        "GradeModel", back_populates="assessment", cascade="all, delete-orphan"
    )

    # Constraints
    __table_args__ = (
        CheckConstraint("weight >= 0 AND weight <= 100.00", name="check_weight"),
        CheckConstraint("max_score IS NULL OR max_score > 0", name="check_max_score"),
        Index("idx_assessments_subject", "subject_id"),
    )


class GradeModel(Base):
    """Grade model"""

    __tablename__ = "grades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("students.id"), nullable=False)
    subject_id: Mapped[int] = mapped_column(Integer, ForeignKey("subjects.id"), nullable=False)
    assessment_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("assessments.id"), nullable=False
    )
    grade_value: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    entered_date: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    notes: Mapped[str | None] = mapped_column(String)

    # Relationships
    student: Mapped["StudentModel"] = relationship("StudentModel", back_populates="grades")
    subject: Mapped["SubjectModel"] = relationship("SubjectModel", back_populates="grades")
    assessment: Mapped["AssessmentModel"] = relationship(
        "AssessmentModel", back_populates="grades"
    )

    # Constraints
    __table_args__ = (
        UniqueConstraint(
            "student_id", "subject_id", "assessment_id", name="uq_grade_student_subject_assessment"
        ),
        Index("idx_grades_student", "student_id"),
        Index("idx_grades_subject", "subject_id"),
        Index("idx_grades_composite", "student_id", "subject_id"),
    )


class GradingConfigurationModel(Base):
    """Grading configuration model"""

    __tablename__ = "grading_configurations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    grading_mode: Mapped[str] = mapped_column(String(20), nullable=False)
    min_grade: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    max_grade: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    passing_grade: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    failing_grade: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    conditional_grade: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    grade_increment: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    rounding_precision: Mapped[int] = mapped_column(Integer, default=2)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)

    # Relationships
    scale_rules: Mapped[List["GradingScaleRuleModel"]] = relationship(
        "GradingScaleRuleModel", back_populates="config", cascade="all, delete-orphan"
    )

    # Constraints
    __table_args__ = (
        CheckConstraint(
            "grading_mode IN ('PERCENTAGE', 'COLLEGE_NUMERICAL')", name="check_grading_mode"
        ),
        CheckConstraint("rounding_precision >= 0 AND rounding_precision <= 4", name="check_precision"),
        CheckConstraint("grade_increment > 0", name="check_increment"),
        Index(
            "idx_active_config",
            "is_active",
            unique=True,
            sqlite_where=text("is_active = 1"),
            postgresql_where=text("is_active = true"),
        ),
    )


class GradingScaleRuleModel(Base):
    """Grading scale rule model"""

    __tablename__ = "grading_scale_rules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    config_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("grading_configurations.id"), nullable=False
    )
    min_value: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    max_value: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    description: Mapped[str] = mapped_column(String(100), nullable=False)
    academic_status: Mapped[str] = mapped_column(String(20), nullable=False)
    display_order: Mapped[int] = mapped_column(Integer, nullable=False)

    # Relationships
    config: Mapped["GradingConfigurationModel"] = relationship(
        "GradingConfigurationModel", back_populates="scale_rules"
    )

    # Constraints
    __table_args__ = (
        CheckConstraint(
            "academic_status IN ('PASS', 'FAIL', 'CONDITIONAL', 'INCOMPLETE')",
            name="check_academic_status",
        ),
        CheckConstraint("max_value >= min_value", name="check_scale_range"),
        Index("idx_scale_rules_config", "config_id"),
        Index("idx_scale_rules_order", "config_id", "display_order"),
    )
