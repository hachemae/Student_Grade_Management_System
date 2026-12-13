"""Grading configuration, grade entry, GWA calculation, and ranking service."""

from dataclasses import dataclass
from decimal import Decimal
from typing import List, Optional

from sqlalchemy.orm import Session

from src.common.constants import (
    DEFAULT_COLLEGE_CONDITIONAL,
    DEFAULT_COLLEGE_FAILING,
    DEFAULT_COLLEGE_PASSING,
    DEFAULT_PERCENTAGE_PASSING,
    MAX_COLLEGE_GRADE,
    MAX_PERCENTAGE_GRADE,
    MIN_COLLEGE_GRADE,
    MIN_PERCENTAGE_GRADE,
)
from src.common.exceptions import NotFoundError, ValidationError
from src.common.logger import logger
from src.common.utils import round_decimal, safe_divide
from src.domain.grading.grading_enums import AcademicStatus, GradingMode
from src.infrastructure.database.models import (
    AssessmentModel,
    GradeModel,
    GradingConfigurationModel,
    StudentModel,
    SubjectModel,
)


@dataclass
class GradeRow:
    """Flattened grade view model safe to use outside a session."""

    id: int
    student_id: int
    student_id_num: str
    student_name: str
    subject_id: int
    subject_code: str
    subject_name: str
    credits: Decimal
    grade_value: Decimal
    status: AcademicStatus
    remarks: str
    notes: str


@dataclass
class StudentSummaryRow:
    """Calculated academic record summary for a student."""

    rank: Optional[int]
    student_id: int
    student_id_num: str
    student_name: str
    course: str
    subjects_count: int
    total_credits: Decimal
    gwa: Optional[Decimal]
    status: AcademicStatus
    remarks: str


@dataclass
class GradeAnalytics:
    """Aggregate class grade analytics (average, highest, lowest, pass/fail)."""

    total_grades: int
    class_average: Optional[Decimal]
    highest_grade: Optional[GradeRow]
    lowest_grade: Optional[GradeRow]
    highest_student: Optional[StudentSummaryRow]
    lowest_student: Optional[StudentSummaryRow]
    passing_students: int
    failing_students: int


def describe_grade(
    value: Decimal,
    grading_mode: str,
    passing_grade: Decimal,
    conditional_grade: Optional[Decimal] = None,
) -> str:
    """Return descriptive academic remarks using the standard College 1.00-5.00 or Percentage scale."""
    if grading_mode == GradingMode.COLLEGE_NUMERICAL.value:
        if value <= Decimal("1.00"):
            return "Excellent (97%–100%)"
        if value <= Decimal("1.25"):
            return "Very Good / Superior (94%–96%)"
        if value <= Decimal("1.50"):
            return "Very Good (91%–93%)"
        if value <= Decimal("1.75"):
            return "Good (88%–90%)"
        if value <= Decimal("2.00"):
            return "Good / Very Satisfactory (85%–87%)"
        if value <= Decimal("2.25"):
            return "Satisfactory (82%–84%)"
        if value <= Decimal("2.50"):
            return "Satisfactory / Fair (79%–81%)"
        if value <= Decimal("2.75"):
            return "Fair (76%–78%)"
        if value <= passing_grade:
            return "Passed (75%)"
        if conditional_grade is not None and value <= conditional_grade:
            return "Conditional (70%–74%)"
        return "Failed (Flat 5)"

    if value >= Decimal("90.00"):
        return "Outstanding"
    if value >= Decimal("85.00"):
        return "Very Satisfactory"
    if value >= Decimal("80.00"):
        return "Satisfactory"
    if value >= passing_grade:
        return "Passed"
    return "Failed"


class GradingService:
    """Service for grading configuration, grade entry, GWA, and rankings."""

    def __init__(self, session: Session):
        self.session = session

    def ensure_default_configs(self) -> GradingConfigurationModel:
        """Ensure College, High School, and Elementary configurations exist."""
        configs = self.session.query(GradingConfigurationModel).all()
        if not configs:
            college = GradingConfigurationModel(
                name="College (Numerical 1.00-5.00)",
                grading_mode=GradingMode.COLLEGE_NUMERICAL.value,
                min_grade=MIN_COLLEGE_GRADE,
                max_grade=MAX_COLLEGE_GRADE,
                passing_grade=DEFAULT_COLLEGE_PASSING,
                failing_grade=DEFAULT_COLLEGE_FAILING,
                conditional_grade=DEFAULT_COLLEGE_CONDITIONAL,
                grade_increment=Decimal("0.25"),
                rounding_precision=2,
                is_active=True,
            )
            high_school = GradingConfigurationModel(
                name="High School (Percentage 0-100)",
                grading_mode=GradingMode.PERCENTAGE.value,
                min_grade=MIN_PERCENTAGE_GRADE,
                max_grade=MAX_PERCENTAGE_GRADE,
                passing_grade=DEFAULT_PERCENTAGE_PASSING,
                failing_grade=Decimal("74.99"),
                conditional_grade=None,
                grade_increment=Decimal("1.00"),
                rounding_precision=2,
                is_active=False,
            )
            elementary = GradingConfigurationModel(
                name="Elementary (Percentage 0-100)",
                grading_mode=GradingMode.PERCENTAGE.value,
                min_grade=MIN_PERCENTAGE_GRADE,
                max_grade=MAX_PERCENTAGE_GRADE,
                passing_grade=DEFAULT_PERCENTAGE_PASSING,
                failing_grade=Decimal("74.99"),
                conditional_grade=None,
                grade_increment=Decimal("1.00"),
                rounding_precision=2,
                is_active=False,
            )
            self.session.add_all([college, high_school, elementary])
            self.session.commit()
            logger.info("Initialized default grading configurations (College default)")
            return college

        # Migrate legacy names if present
        by_name = {c.name: c for c in configs}
        migrated = False
        for old_college in ("College Numerical (1.00-5.00)", "College (NBSC 1.00-5.00)"):
            if old_college in by_name and "College (Numerical 1.00-5.00)" not in by_name:
                c = by_name[old_college]
                c.name = "College (Numerical 1.00-5.00)"
                by_name[c.name] = c
                migrated = True

        if "Percentage System (0-100)" in by_name and "High School (Percentage 0-100)" not in by_name:
            p = by_name["Percentage System (0-100)"]
            p.name = "High School (Percentage 0-100)"
            by_name[p.name] = p
            migrated = True

        if "Elementary (Percentage 0-100)" not in by_name:
            elem = GradingConfigurationModel(
                name="Elementary (Percentage 0-100)",
                grading_mode=GradingMode.PERCENTAGE.value,
                min_grade=MIN_PERCENTAGE_GRADE,
                max_grade=MAX_PERCENTAGE_GRADE,
                passing_grade=DEFAULT_PERCENTAGE_PASSING,
                failing_grade=Decimal("74.99"),
                conditional_grade=None,
                grade_increment=Decimal("1.00"),
                rounding_precision=2,
                is_active=False,
            )
            self.session.add(elem)
            by_name[elem.name] = elem
            migrated = True

        if migrated:
            self.session.flush()
            college = by_name.get("College (Numerical 1.00-5.00)")
            if college and not college.is_active:
                self.session.query(GradingConfigurationModel).filter(
                    GradingConfigurationModel.is_active.is_(True)
                ).update({GradingConfigurationModel.is_active: False})
                self.session.flush()
                college.is_active = True
            self.session.commit()

        active = (
            self.session.query(GradingConfigurationModel)
            .filter(GradingConfigurationModel.is_active.is_(True))
            .first()
        )
        if not active:
            configs[0].is_active = True
            self.session.commit()
            return configs[0]
        return active

    def get_active_config(self) -> GradingConfigurationModel:
        """Get the active grading configuration."""
        return self.ensure_default_configs()

    def get_all_configs(self) -> List[GradingConfigurationModel]:
        """Return all grading configurations."""
        self.ensure_default_configs()
        return (
            self.session.query(GradingConfigurationModel)
            .order_by(GradingConfigurationModel.id.asc())
            .all()
        )

    def set_active_config(self, config_id: int) -> GradingConfigurationModel:
        """Switch the active grading configuration."""
        target = (
            self.session.query(GradingConfigurationModel)
            .filter(GradingConfigurationModel.id == config_id)
            .first()
        )
        if not target:
            raise NotFoundError(f"Grading configuration {config_id} not found.")

        # Clear active flag first to satisfy partial unique index idx_active_config
        self.session.query(GradingConfigurationModel).filter(
            GradingConfigurationModel.is_active.is_(True)
        ).update({GradingConfigurationModel.is_active: False})
        self.session.flush()

        target.is_active = True
        self.session.commit()
        self.session.refresh(target)
        logger.info(f"Switched active grading config to: {target.name}")
        return target

    def update_passing_grade(
        self,
        config_id: int,
        passing_grade: Decimal,
        conditional_grade: Optional[Decimal] = None,
    ) -> GradingConfigurationModel:
        """Update passing/conditional thresholds for a configuration."""
        config = (
            self.session.query(GradingConfigurationModel)
            .filter(GradingConfigurationModel.id == config_id)
            .first()
        )
        if not config:
            raise NotFoundError(f"Grading configuration {config_id} not found.")

        if passing_grade < config.min_grade or passing_grade > config.max_grade:
            raise ValidationError(
                f"Passing grade must be between {config.min_grade} and {config.max_grade}."
            )

        if conditional_grade is not None:
            if conditional_grade < config.min_grade or conditional_grade > config.max_grade:
                raise ValidationError(
                    f"Conditional grade must be between {config.min_grade} and {config.max_grade}."
                )

        config.passing_grade = passing_grade
        config.conditional_grade = conditional_grade
        self.session.commit()
        self.session.refresh(config)
        return config

    def validate_grade(
        self, value: Decimal, config: GradingConfigurationModel
    ) -> Decimal:
        """Validate grade value against active configuration bounds."""
        if value < config.min_grade or value > config.max_grade:
            raise ValidationError(
                f"Grade must be between {config.min_grade} and {config.max_grade} "
                f"for {config.name}."
            )
        return round_decimal(value, config.rounding_precision)

    def evaluate_grade(
        self, value: Decimal, config: GradingConfigurationModel
    ) -> AcademicStatus:
        """Determine PASS / CONDITIONAL / FAIL status for a grade value."""
        if config.grading_mode == GradingMode.COLLEGE_NUMERICAL.value:
            # Lower is better: 1.00 highest, 3.00 passing, 4.00 conditional, 5.00 failing
            if value <= config.passing_grade:
                return AcademicStatus.PASS
            if config.conditional_grade is not None and value <= config.conditional_grade:
                return AcademicStatus.CONDITIONAL
            return AcademicStatus.FAIL

        # Percentage mode: higher is better
        if value >= config.passing_grade:
            return AcademicStatus.PASS
        return AcademicStatus.FAIL

    def get_grade_remarks(
        self, value: Decimal, config: GradingConfigurationModel
    ) -> str:
        """Return descriptive academic remarks (College or Percentage scale)."""
        return describe_grade(
            value,
            config.grading_mode,
            config.passing_grade,
            config.conditional_grade,
        )

    def _get_or_create_primary_assessment(self, subject_id: int) -> AssessmentModel:
        assessment = (
            self.session.query(AssessmentModel)
            .filter(AssessmentModel.subject_id == subject_id)
            .order_by(AssessmentModel.assessment_order.asc(), AssessmentModel.id.asc())
            .first()
        )
        if assessment:
            return assessment

        assessment = AssessmentModel(
            subject_id=subject_id,
            name="Final Grade",
            weight=Decimal("100.00"),
            max_score=Decimal("100.00"),
            assessment_order=1,
        )
        self.session.add(assessment)
        self.session.flush()
        return assessment

    def get_student_registered_subject_ids(self, student_id: int) -> List[int]:
        """Return distinct subject IDs the student is registered in."""
        rows = (
            self.session.query(GradeModel.subject_id)
            .filter(GradeModel.student_id == student_id)
            .distinct()
            .all()
        )
        return [r[0] for r in rows]

    def set_student_subjects(self, student_id: int, subject_ids: List[int]) -> None:
        """Register student in selected subjects (preserving existing graded records)."""
        target_ids = set(subject_ids)
        existing_rows = (
            self.session.query(GradeModel)
            .filter(GradeModel.student_id == student_id)
            .all()
        )
        existing_subject_ids = {r.subject_id for r in existing_rows}

        for row in existing_rows:
            if row.subject_id not in target_ids and row.grade_value is None:
                self.session.delete(row)

        for subj_id in target_ids:
            if subj_id not in existing_subject_ids:
                assessment = self._get_or_create_primary_assessment(subj_id)
                self.session.add(
                    GradeModel(
                        student_id=student_id,
                        subject_id=subj_id,
                        assessment_id=assessment.id,
                        grade_value=None,
                    )
                )

        self.session.commit()

    def upsert_grade(
        self,
        student_id: int,
        subject_id: int,
        grade_value: Decimal,
        notes: Optional[str] = None,
    ) -> GradeModel:
        """Create or update a student's grade for a subject."""
        config = self.get_active_config()
        clean_value = self.validate_grade(grade_value, config)
        assessment = self._get_or_create_primary_assessment(subject_id)

        existing = (
            self.session.query(GradeModel)
            .filter(
                GradeModel.student_id == student_id,
                GradeModel.subject_id == subject_id,
                GradeModel.assessment_id == assessment.id,
            )
            .first()
        )
        if existing:
            existing.grade_value = clean_value
            existing.notes = notes.strip() if notes else None
            self.session.commit()
            self.session.refresh(existing)
            return existing

        grade = GradeModel(
            student_id=student_id,
            subject_id=subject_id,
            assessment_id=assessment.id,
            grade_value=clean_value,
            notes=notes.strip() if notes else None,
        )
        self.session.add(grade)
        self.session.commit()
        self.session.refresh(grade)
        return grade

    def delete_grade(self, grade_id: int) -> bool:
        """Delete a grade record by ID."""
        grade = (
            self.session.query(GradeModel).filter(GradeModel.id == grade_id).first()
        )
        if not grade:
            return False
        self.session.delete(grade)
        self.session.commit()
        return True

    def get_all_grades(self) -> List[GradeRow]:
        """Return all recorded grades joined with student and subject info."""
        config = self.get_active_config()
        rows = (
            self.session.query(GradeModel, StudentModel, SubjectModel)
            .join(StudentModel, GradeModel.student_id == StudentModel.id)
            .join(SubjectModel, GradeModel.subject_id == SubjectModel.id)
            .order_by(StudentModel.last_name.asc(), SubjectModel.code.asc())
            .all()
        )

        result: List[GradeRow] = []
        for grade, student, subject in rows:
            if grade.grade_value is None:
                continue
            status = self.evaluate_grade(grade.grade_value, config)
            remarks = self.get_grade_remarks(grade.grade_value, config)
            result.append(
                GradeRow(
                    id=grade.id,
                    student_id=student.id,
                    student_id_num=student.student_id_num,
                    student_name=f"{student.last_name}, {student.first_name}",
                    subject_id=subject.id,
                    subject_code=subject.code,
                    subject_name=subject.name,
                    credits=Decimal(str(subject.credits)),
                    grade_value=Decimal(str(grade.grade_value)),
                    status=status,
                    remarks=remarks,
                    notes=grade.notes or "",
                )
            )
        return result

    def get_student_summaries(self) -> List[StudentSummaryRow]:
        """Compute credit-weighted GWA, academic status, and rankings for all students."""
        config = self.get_active_config()
        students = (
            self.session.query(StudentModel)
            .order_by(StudentModel.last_name.asc(), StudentModel.first_name.asc())
            .all()
        )
        grade_rows = self.get_all_grades()

        by_student: dict[int, List[GradeRow]] = {}
        for g in grade_rows:
            by_student.setdefault(g.student_id, []).append(g)

        summaries: List[StudentSummaryRow] = []
        for s in students:
            s_grades = by_student.get(s.id, [])
            if not s_grades:
                summaries.append(
                    StudentSummaryRow(
                        rank=None,
                        student_id=s.id,
                        student_id_num=s.student_id_num,
                        student_name=f"{s.last_name}, {s.first_name}",
                        course=s.course or "—",
                        subjects_count=0,
                        total_credits=Decimal("0.0"),
                        gwa=None,
                        status=AcademicStatus.INCOMPLETE,
                        remarks="No Grades",
                    )
                )
                continue

            total_weighted = sum(g.grade_value * g.credits for g in s_grades)
            total_credits = sum(g.credits for g in s_grades)
            raw_gwa = safe_divide(total_weighted, total_credits)
            gwa = round_decimal(raw_gwa, config.rounding_precision)
            status = self.evaluate_grade(gwa, config)
            remarks = self.get_grade_remarks(gwa, config)

            summaries.append(
                StudentSummaryRow(
                    rank=None,
                    student_id=s.id,
                    student_id_num=s.student_id_num,
                    student_name=f"{s.last_name}, {s.first_name}",
                    course=s.course or "—",
                    subjects_count=len(s_grades),
                    total_credits=total_credits,
                    gwa=gwa,
                    status=status,
                    remarks=remarks,
                )
            )

        # Rank graded students (ascending for College Numerical, descending for Percentage)
        graded = [row for row in summaries if row.gwa is not None]
        reverse_sort = config.grading_mode != GradingMode.COLLEGE_NUMERICAL.value
        graded.sort(key=lambda r: r.gwa, reverse=reverse_sort)

        prev_gwa = None
        current_rank = 0
        for idx, row in enumerate(graded, start=1):
            if row.gwa != prev_gwa:
                current_rank = idx
                prev_gwa = row.gwa
            row.rank = current_rank

        ungraded = [row for row in summaries if row.gwa is None]
        return graded + ungraded

    def get_grade_analytics(self) -> GradeAnalytics:
        """Compute class average, highest/lowest grades, and pass/fail counts."""
        config = self.get_active_config()
        grades = self.get_all_grades()
        summaries = self.get_student_summaries()
        graded_students = [s for s in summaries if s.gwa is not None]

        passing = sum(1 for s in graded_students if s.status == AcademicStatus.PASS)
        failing = sum(
            1
            for s in graded_students
            if s.status in (AcademicStatus.FAIL, AcademicStatus.CONDITIONAL)
        )

        if not grades:
            return GradeAnalytics(
                total_grades=0,
                class_average=None,
                highest_grade=None,
                lowest_grade=None,
                highest_student=None,
                lowest_student=None,
                passing_students=passing,
                failing_students=failing,
            )

        is_college = config.grading_mode == GradingMode.COLLEGE_NUMERICAL.value
        # In College Numerical, 1.00 (min) is highest and 5.00 (max) is lowest
        if is_college:
            highest_grade = min(grades, key=lambda g: g.grade_value)
            lowest_grade = max(grades, key=lambda g: g.grade_value)
        else:
            highest_grade = max(grades, key=lambda g: g.grade_value)
            lowest_grade = min(grades, key=lambda g: g.grade_value)

        avg_raw = safe_divide(
            sum(g.grade_value for g in grades), Decimal(len(grades))
        )
        class_average = round_decimal(avg_raw, config.rounding_precision)

        highest_student = graded_students[0] if graded_students else None
        lowest_student = graded_students[-1] if graded_students else None

        return GradeAnalytics(
            total_grades=len(grades),
            class_average=class_average,
            highest_grade=highest_grade,
            lowest_grade=lowest_grade,
            highest_student=highest_student,
            lowest_student=lowest_student,
            passing_students=passing,
            failing_students=failing,
        )
