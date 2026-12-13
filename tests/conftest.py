"""Pytest configuration and fixtures"""

import pytest
from decimal import Decimal
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.infrastructure.database.models import Base
from src.infrastructure.database.connection import DatabaseManager
from src.domain.grading.grading_enums import GradingMode


@pytest.fixture(scope="function")
def db_session():
    """
    Create an in-memory SQLite database for testing.
    
    Yields:
        SQLAlchemy Session instance
    """
    # Create in-memory database
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    yield session
    
    session.close()


@pytest.fixture(scope="function")
def db_manager():
    """
    Create a DatabaseManager with in-memory database.
    
    Returns:
        DatabaseManager instance
    """
    manager = DatabaseManager(in_memory=True)
    manager.create_all_tables()
    return manager


@pytest.fixture
def percentage_config_data():
    """Sample percentage grading configuration data"""
    return {
        "name": "Percentage System",
        "grading_mode": GradingMode.PERCENTAGE,
        "min_grade": Decimal("0.00"),
        "max_grade": Decimal("100.00"),
        "passing_grade": Decimal("75.00"),
        "failing_grade": Decimal("74.99"),
        "conditional_grade": None,
        "grade_increment": Decimal("1.00"),
        "rounding_precision": 2,
    }


@pytest.fixture
def college_config_data():
    """Sample college numerical grading configuration data"""
    return {
        "name": "College Numerical System",
        "grading_mode": GradingMode.COLLEGE_NUMERICAL,
        "min_grade": Decimal("1.00"),
        "max_grade": Decimal("5.00"),
        "passing_grade": Decimal("3.00"),
        "failing_grade": Decimal("5.00"),
        "conditional_grade": Decimal("4.00"),
        "grade_increment": Decimal("0.25"),
        "rounding_precision": 2,
    }


@pytest.fixture
def sample_student_data():
    """Sample student data"""
    return {
        "student_id_num": "2024-00001",
        "first_name": "Alice",
        "last_name": "Smith",
        "course": "Computer Science",
        "year_level": 4,
        "status": "ACTIVE",
    }


@pytest.fixture
def sample_subject_data():
    """Sample subject data"""
    return {
        "code": "CS101",
        "name": "Introduction to Programming",
        "credits": Decimal("3.0"),
    }
