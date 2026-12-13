"""Custom exception classes"""


class SGMSException(Exception):
    """Base exception for all SGMS errors"""

    pass


class ValidationError(SGMSException):
    """Raised when data validation fails"""

    pass


class DatabaseError(SGMSException):
    """Raised when database operations fail"""

    pass


class ConfigurationError(SGMSException):
    """Raised when configuration is invalid"""

    pass


class CalculationError(SGMSException):
    """Raised when grade calculations fail"""

    pass


class NotFoundError(SGMSException):
    """Raised when a requested entity is not found"""

    pass


class DuplicateError(SGMSException):
    """Raised when attempting to create a duplicate entity"""

    pass


class GradingSystemError(SGMSException):
    """Raised when grading system operations fail"""

    pass
