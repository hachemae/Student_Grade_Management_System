"""Student repository for database operations"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from src.infrastructure.database.models import StudentModel
from src.infrastructure.repositories.base_repository import BaseRepository
from src.common.logger import logger
from src.common.exceptions import DatabaseError, DuplicateError


class StudentRepository(BaseRepository[StudentModel]):
    """Repository for student database operations"""

    def __init__(self, session: Session):
        """
        Initialize student repository.

        Args:
            session: Database session
        """
        super().__init__(StudentModel, session)

    def get_by_student_id_num(self, student_id_num: str) -> Optional[StudentModel]:
        """
        Get student by student ID number.

        Args:
            student_id_num: Student ID number (e.g., "2024-00001")

        Returns:
            Student if found, None otherwise
        """
        try:
            return self.session.query(StudentModel).filter(
                StudentModel.student_id_num == student_id_num
            ).first()
        except SQLAlchemyError as e:
            logger.error(f"Failed to get student by student_id_num: {e}")
            raise DatabaseError(f"Failed to retrieve student: {str(e)}")

    def search(self, query: str) -> List[StudentModel]:
        """
        Search students by name or student ID.

        Args:
            query: Search query

        Returns:
            List of matching students
        """
        try:
            search_pattern = f"%{query}%"
            return self.session.query(StudentModel).filter(
                (StudentModel.first_name.ilike(search_pattern)) |
                (StudentModel.last_name.ilike(search_pattern)) |
                (StudentModel.student_id_num.ilike(search_pattern))
            ).all()
        except SQLAlchemyError as e:
            logger.error(f"Failed to search students: {e}")
            raise DatabaseError(f"Failed to search students: {str(e)}")

    def get_by_section(self, section_id: int) -> List[StudentModel]:
        """
        Get all students in a section.

        Args:
            section_id: Section ID

        Returns:
            List of students in the section
        """
        try:
            return self.session.query(StudentModel).filter(
                StudentModel.section_id == section_id
            ).all()
        except SQLAlchemyError as e:
            logger.error(f"Failed to get students by section: {e}")
            raise DatabaseError(f"Failed to retrieve students: {str(e)}")

    def get_by_status(self, status: str) -> List[StudentModel]:
        """
        Get all students with a specific status.

        Args:
            status: Student status (ACTIVE, INACTIVE, GRADUATED, WITHDRAWN)

        Returns:
            List of students with the status
        """
        try:
            return self.session.query(StudentModel).filter(
                StudentModel.status == status
            ).all()
        except SQLAlchemyError as e:
            logger.error(f"Failed to get students by status: {e}")
            raise DatabaseError(f"Failed to retrieve students: {str(e)}")

    def student_id_exists(self, student_id_num: str, exclude_id: Optional[int] = None) -> bool:
        """
        Check if student ID number already exists.

        Args:
            student_id_num: Student ID number to check
            exclude_id: Optional ID to exclude (for updates)

        Returns:
            True if exists, False otherwise
        """
        try:
            query = self.session.query(StudentModel).filter(
                StudentModel.student_id_num == student_id_num
            )
            
            if exclude_id is not None:
                query = query.filter(StudentModel.id != exclude_id)
            
            return query.first() is not None
        except SQLAlchemyError as e:
            logger.error(f"Failed to check student ID existence: {e}")
            raise DatabaseError(f"Failed to check student ID: {str(e)}")

    def add(self, entity: StudentModel) -> StudentModel:
        """
        Add a new student with duplicate check.

        Args:
            entity: Student to add

        Returns:
            Added student

        Raises:
            DuplicateError: If student ID already exists
        """
        if self.student_id_exists(entity.student_id_num):
            raise DuplicateError(
                f"Student ID '{entity.student_id_num}' already exists"
            )
        return super().add(entity)
