"""Unit tests for utility functions"""

import pytest
from decimal import Decimal

from src.common.utils import (
    round_decimal,
    format_grade,
    validate_decimal_range,
    safe_divide,
    parse_decimal,
)


class TestRoundDecimal:
    """Test decimal rounding"""

    def test_round_half_up(self):
        """Test ROUND_HALF_UP rounding"""
        assert round_decimal(Decimal("1.625"), 2) == Decimal("1.63")
        assert round_decimal(Decimal("1.624"), 2) == Decimal("1.62")
        assert round_decimal(Decimal("1.5"), 1) == Decimal("1.5")

    def test_precision_zero(self):
        """Test rounding to whole numbers"""
        assert round_decimal(Decimal("1.5"), 0) == Decimal("2")
        assert round_decimal(Decimal("1.4"), 0) == Decimal("1")

    def test_precision_clamping(self):
        """Test precision is clamped to 0-4 range"""
        # Negative precision should be treated as 0
        assert round_decimal(Decimal("1.5"), -1) == Decimal("2")
        # Precision > 4 should be treated as 4
        result = round_decimal(Decimal("1.123456"), 10)
        assert result == Decimal("1.1235")


class TestFormatGrade:
    """Test grade formatting"""

    def test_format_with_precision(self):
        """Test formatting with different precisions"""
        assert format_grade(Decimal("1.25"), 2) == "1.25"
        assert format_grade(Decimal("95"), 2) == "95.00"
        assert format_grade(Decimal("1.5"), 1) == "1.5"


class TestValidateDecimalRange:
    """Test decimal range validation"""

    def test_within_range(self):
        """Test values within range"""
        assert validate_decimal_range(
            Decimal("2.00"), Decimal("1.00"), Decimal("5.00")
        ) is True

    def test_at_boundaries(self):
        """Test values at range boundaries"""
        assert validate_decimal_range(
            Decimal("1.00"), Decimal("1.00"), Decimal("5.00")
        ) is True
        assert validate_decimal_range(
            Decimal("5.00"), Decimal("1.00"), Decimal("5.00")
        ) is True

    def test_outside_range(self):
        """Test values outside range"""
        assert validate_decimal_range(
            Decimal("0.99"), Decimal("1.00"), Decimal("5.00")
        ) is False
        assert validate_decimal_range(
            Decimal("5.01"), Decimal("1.00"), Decimal("5.00")
        ) is False


class TestSafeDivide:
    """Test safe division"""

    def test_normal_division(self):
        """Test normal division"""
        result = safe_divide(Decimal("10"), Decimal("2"))
        assert result == Decimal("5")

    def test_division_by_zero(self):
        """Test division by zero returns default"""
        result = safe_divide(Decimal("10"), Decimal("0"), default=None)
        assert result is None

        result = safe_divide(Decimal("10"), Decimal("0"), default=Decimal("0"))
        assert result == Decimal("0")


class TestParseDecimal:
    """Test decimal parsing"""

    def test_valid_strings(self):
        """Test parsing valid decimal strings"""
        assert parse_decimal("1.25") == Decimal("1.25")
        assert parse_decimal("100") == Decimal("100")
        assert parse_decimal("0.5") == Decimal("0.5")

    def test_invalid_strings(self):
        """Test parsing invalid strings"""
        assert parse_decimal("abc") is None
        assert parse_decimal("") is None
        assert parse_decimal(None) is None
