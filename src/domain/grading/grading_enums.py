"""Enumerations for grading system"""

from enum import Enum


class GradingMode(str, Enum):
    """Grading system modes"""

    PERCENTAGE = "PERCENTAGE"
    COLLEGE_NUMERICAL = "COLLEGE_NUMERICAL"


class AcademicStatus(str, Enum):
    """Academic performance status"""

    PASS = "PASS"
    FAIL = "FAIL"
    CONDITIONAL = "CONDITIONAL"
    INCOMPLETE = "INCOMPLETE"


class StudentStatus(str, Enum):
    """Student enrollment status"""

    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    GRADUATED = "GRADUATED"
    WITHDRAWN = "WITHDRAWN"
