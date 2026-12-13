"""Application-wide constants"""

from decimal import Decimal

# Application metadata
APP_NAME = "Student Grade Management System"
APP_VERSION = "1.0.0"
APP_ORGANIZATION = "SGMS"

# Database
DEFAULT_DB_NAME = "student_grades.db"
DB_TIMEOUT = 30.0  # seconds

# Decimal precision
DEFAULT_ROUNDING_PRECISION = 2
MAX_ROUNDING_PRECISION = 4

# Grade validation
MIN_PERCENTAGE_GRADE = Decimal("0.00")
MAX_PERCENTAGE_GRADE = Decimal("100.00")
MIN_COLLEGE_GRADE = Decimal("1.00")
MAX_COLLEGE_GRADE = Decimal("5.00")

# Default grading thresholds (configurable by user)
DEFAULT_PERCENTAGE_PASSING = Decimal("75.00")
DEFAULT_COLLEGE_PASSING = Decimal("3.00")
DEFAULT_COLLEGE_FAILING = Decimal("5.00")
DEFAULT_COLLEGE_CONDITIONAL = Decimal("4.00")

# UI constants
WINDOW_MIN_WIDTH = 1024
WINDOW_MIN_HEIGHT = 768
TABLE_ROW_HEIGHT = 35

# File paths
DATA_DIR = "data"
REPORTS_DIR = "reports"
BACKUP_DIR = "backup"
