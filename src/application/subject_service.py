"""Subject service - business logic for subject and assessment management."""

from datetime import date
from decimal import Decimal
from typing import List

from sqlalchemy.orm import Session

from src.common.exceptions import DuplicateError, NotFoundError, ValidationError
from src.common.logger import logger
from src.infrastructure.database.models import (
    AcademicTermModel,
    AssessmentModel,
    SubjectModel,
)
from src.infrastructure.repositories.base_repository import BaseRepository


class SubjectService:
    """Service for subject management operations."""

    def __init__(self, session: Session):
        self.session = session
        self.repository = BaseRepository(SubjectModel, session)

    def ensure_default_term(self) -> AcademicTermModel:
        """Return the active academic term, creating a default one if none exists."""
        active = (
            self.session.query(AcademicTermModel)
            .filter(AcademicTermModel.is_active.is_(True))
            .first()
        )
        if active:
            return active

        existing = self.session.query(AcademicTermModel).first()
        if existing:
            existing.is_active = True
            self.session.commit()
            return existing

        term = AcademicTermModel(
            name="Academic Year 2026-2027 (Term 1)",
            start_date=date(2026, 8, 1),
            end_date=date(2026, 12, 20),
            is_active=True,
        )
        self.session.add(term)
        self.session.commit()
        self.session.refresh(term)
        logger.info(f"Created default academic term: {term.name}")
        return term

    def get_all_subjects(self) -> List[SubjectModel]:
        """Return all subjects sorted by code."""
        return (
            self.session.query(SubjectModel)
            .order_by(SubjectModel.code.asc())
            .all()
        )

    def create_subject(self, code: str, name: str, credits: Decimal) -> SubjectModel:
        """Create a new subject with a default 100% assessment."""
        code_clean = code.strip().upper()
        name_clean = name.strip()

        self._validate(code_clean, name_clean, credits)

        duplicate = (
            self.session.query(SubjectModel)
            .filter(SubjectModel.code == code_clean)
            .first()
        )
        if duplicate:
            raise DuplicateError(f"Subject code '{code_clean}' already exists.")

        term = self.ensure_default_term()
        subject = SubjectModel(
            code=code_clean,
            name=name_clean,
            credits=credits,
            term_id=term.id,
        )
        created = self.repository.add(subject)

        # Create default assessment so grades can be recorded immediately
        default_assessment = AssessmentModel(
            subject_id=created.id,
            name="Final Grade",
            weight=Decimal("100.00"),
            max_score=Decimal("100.00"),
            assessment_order=1,
        )
        self.session.add(default_assessment)
        self.session.commit()
        logger.info(f"Created subject: {created.code}")
        return created

    def update_subject(
        self, subject_id: int, code: str, name: str, credits: Decimal
    ) -> SubjectModel:
        """Update an existing subject."""
        subject = self.repository.get_by_id(subject_id)
        if not subject:
            raise NotFoundError(f"Subject with ID {subject_id} not found.")

        code_clean = code.strip().upper()
        name_clean = name.strip()
        self._validate(code_clean, name_clean, credits)

        duplicate = (
            self.session.query(SubjectModel)
            .filter(SubjectModel.code == code_clean, SubjectModel.id != subject_id)
            .first()
        )
        if duplicate:
            raise DuplicateError(f"Subject code '{code_clean}' already exists.")

        subject.code = code_clean
        subject.name = name_clean
        subject.credits = credits
        return self.repository.update(subject)

    def delete_subject(self, subject_id: int) -> bool:
        """Delete a subject by ID."""
        return self.repository.delete(subject_id)

    def _validate(self, code: str, name: str, credits: Decimal):
        if not code:
            raise ValidationError("Subject code is required.")
        if len(code) > 20:
            raise ValidationError("Subject code must be 20 characters or fewer.")
        if not name:
            raise ValidationError("Subject name is required.")
        if len(name) > 200:
            raise ValidationError("Subject name must be 200 characters or fewer.")
        if credits <= Decimal("0") or credits > Decimal("10.0"):
            raise ValidationError("Credits must be greater than 0 and at most 10.0.")
