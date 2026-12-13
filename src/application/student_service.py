"""Student service - business logic for student management"""

from typing import List, Optional
from decimal import Decimal
from sqlalchemy.orm import Session

from src.infrastructure.database.models import StudentModel
from src.infrastructure.repositories.student_repository import StudentRepository
from src.common.logger import logger
from src.common.exceptions import ValidationError, NotFoundError, DuplicateError


class StudentService:
    """Service for student management operations"""

    def __init__(self, session: Session):
        """
        Initialize student service.

        Args:
            session: Database session
        """
        self.repository = StudentRepository(session)

    def create_student(
        self,
        student_id_num: str,
        first_name: str,
        last_name: str,
        course: Optional[str] = None,
        year_level: Optional[int] = None,
        section_id: Optional[int] = None,
        status: str = "ACTIVE"
    ) -> StudentModel:
        """
        Create a new student.

        Args:
            student_id_num: Student ID number
            first_name: First name
            last_name: Last name
            course: Course/program
            year_level: Year level (1-6)
            section_id: Section ID
            status: Student status

        Returns:
            Created student

        Raises:
            ValidationError: If validation fails
            DuplicateError: If student ID already exists
        """
        # Validate inputs
        self._validate_student_data(
            student_id_num, first_name, last_name, year_level, status
        )

        # Create student model
        student = StudentModel(
            student_id_num=student_id_num.strip(),
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            course=course.strip() if course else None,
            year_level=year_level,
            section_id=section_id,
            status=status
        )

        # Save to database
        created_student = self.repository.add(student)
        logger.info(f"Created student: {created_student.student_id_num}")
        return created_student

    def update_student(
        self,
        student_id: int,
        student_id_num: str,
        first_name: str,
        last_name: str,
        course: Optional[str] = None,
        year_level: Optional[int] = None,
        section_id: Optional[int] = None,
        status: str = "ACTIVE"
    ) -> StudentModel:
        """
        Update an existing student.

        Args:
            student_id: Student database ID
            student_id_num: Student ID number
            first_name: First name
            last_name: Last name
            course: Course/program
            year_level: Year level
            section_id: Section ID
            status: Student status

        Returns:
            Updated student

        Raises:
            ValidationError: If validation fails
            NotFoundError: If student not found
            DuplicateError: If student ID already exists for another student
        """
        # Get existing student
        student = self.repository.get_by_id(student_id)
        if student is None:
            raise NotFoundError(f"Student with ID {student_id} not found")

        # Validate inputs
        self._validate_student_data(
            student_id_num, first_name, last_name, year_level, status
        )

        # Check for duplicate student ID (excluding current student)
        if self.repository.student_id_exists(student_id_num, exclude_id=student_id):
            raise DuplicateError(f"Student ID '{student_id_num}' already exists")

        # Update fields
        student.student_id_num = student_id_num.strip()
        student.first_name = first_name.strip()
        student.last_name = last_name.strip()
        student.course = course.strip() if course else None
        student.year_level = year_level
        student.section_id = section_id
        student.status = status

        # Save changes
        updated_student = self.repository.update(student)
        logger.info(f"Updated student: {updated_student.student_id_num}")
        return updated_student

    def delete_student(self, student_id: int) -> bool:
        """
        Delete a student.

        Args:
            student_id: Student database ID

        Returns:
            True if deleted, False if not found
        """
        deleted = self.repository.delete(student_id)
        if deleted:
            logger.info(f"Deleted student ID: {student_id}")
        return deleted

    def get_student_by_id(self, student_id: int) -> Optional[StudentModel]:
        """
        Get student by database ID.

        Args:
            student_id: Student database ID

        Returns:
            Student if found, None otherwise
        """
        return self.repository.get_by_id(student_id)

    def get_student_by_student_id_num(self, student_id_num: str) -> Optional[StudentModel]:
        """
        Get student by student ID number.

        Args:
            student_id_num: Student ID number

        Returns:
            Student if found, None otherwise
        """
        return self.repository.get_by_student_id_num(student_id_num)

    def get_all_students(self) -> List[StudentModel]:
        """
        Get all students.

        Returns:
            List of all students
        """
        return self.repository.get_all()

    def search_students(self, query: str) -> List[StudentModel]:
        """
        Search students by name or student ID.

        Args:
            query: Search query

        Returns:
            List of matching students
        """
        if not query or not query.strip():
            return self.get_all_students()
        return self.repository.search(query.strip())

    def get_active_students(self) -> List[StudentModel]:
        """
        Get all active students.

        Returns:
            List of active students
        """
        return self.repository.get_by_status("ACTIVE")

    def get_students_by_section(self, section_id: int) -> List[StudentModel]:
        """
        Get students in a section.

        Args:
            section_id: Section ID

        Returns:
            List of students in section
        """
        return self.repository.get_by_section(section_id)

    def _validate_student_data(
        self,
        student_id_num: str,
        first_name: str,
        last_name: str,
        year_level: Optional[int],
        status: str
    ) -> None:
        """
        Validate student data.

        Args:
            student_id_num: Student ID number
            first_name: First name
            last_name: Last name
            year_level: Year level
            status: Student status

        Raises:
            ValidationError: If validation fails
        """
        # Validate student ID
        if not student_id_num or not student_id_num.strip():
            raise ValidationError("Student ID is required")

        if len(student_id_num.strip()) > 50:
            raise ValidationError("Student ID must be 50 characters or less")

        # Validate names
        if not first_name or not first_name.strip():
            raise ValidationError("First name is required")

        if not last_name or not last_name.strip():
            raise ValidationError("Last name is required")

        if len(first_name.strip()) > 100:
            raise ValidationError("First name must be 100 characters or less")

        if len(last_name.strip()) > 100:
            raise ValidationError("Last name must be 100 characters or less")

        # Validate year level
        if year_level is not None:
            if year_level < 1 or year_level > 6:
                raise ValidationError("Year level must be between 1 and 6")

        # Validate status
        valid_statuses = ["ACTIVE", "INACTIVE", "GRADUATED", "WITHDRAWN"]
        if status not in valid_statuses:
            raise ValidationError(
                f"Status must be one of: {', '.join(valid_statuses)}"
            )
