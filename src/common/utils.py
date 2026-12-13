"""Utility functions"""

from decimal import Decimal, ROUND_HALF_UP, InvalidOperation
from typing import Optional


def round_decimal(value: Decimal, precision: int = 2) -> Decimal:
    """
    Round a Decimal value to specified precision using ROUND_HALF_UP.

    Args:
        value: Decimal value to round
        precision: Number of decimal places (0-4)

    Returns:
        Rounded Decimal value
    """
    if precision < 0:
        precision = 0
    elif precision > 4:
        precision = 4

    quantize_string = "1" if precision == 0 else f"0.{'0' * precision}"
    return value.quantize(Decimal(quantize_string), rounding=ROUND_HALF_UP)


def format_grade(value: Decimal, precision: int = 2) -> str:
    """
    Format a grade value for display.

    Args:
        value: Grade value
        precision: Decimal precision

    Returns:
        Formatted string
    """
    return f"{value:.{precision}f}"


def validate_decimal_range(
    value: Decimal, min_value: Decimal, max_value: Decimal
) -> bool:
    """
    Check if a decimal value is within a specified range (inclusive).

    Args:
        value: Value to check
        min_value: Minimum allowed value
        max_value: Maximum allowed value

    Returns:
        True if value is within range, False otherwise
    """
    return min_value <= value <= max_value


def safe_divide(
    numerator: Decimal, denominator: Decimal, default: Optional[Decimal] = None
) -> Optional[Decimal]:
    """
    Safely divide two Decimal values, returning default on division by zero.

    Args:
        numerator: Numerator
        denominator: Denominator
        default: Value to return if denominator is zero

    Returns:
        Result of division, or default if denominator is zero
    """
    if denominator == 0:
        return default
    return numerator / denominator


def parse_decimal(value: str) -> Optional[Decimal]:
    """
    Parse a string to Decimal, returning None on failure.

    Args:
        value: String to parse

    Returns:
        Decimal value or None if parsing fails
    """
    try:
        return Decimal(value)
    except (ValueError, TypeError, InvalidOperation):
        return None
