"""Quick test to verify parse_decimal fix"""
import sys
from decimal import Decimal

# Add src to path
sys.path.insert(0, '.')

from src.common.utils import parse_decimal

print("Testing parse_decimal fix...")
print("-" * 50)

# Test valid strings
test_cases_valid = [
    ("1.25", Decimal("1.25")),
    ("100", Decimal("100")),
    ("0.5", Decimal("0.5")),
]

print("\n1. Testing valid strings:")
all_valid_passed = True
for input_val, expected in test_cases_valid:
    result = parse_decimal(input_val)
    passed = result == expected
    all_valid_passed = all_valid_passed and passed
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"   {status}: parse_decimal('{input_val}') = {result}")

# Test invalid strings
test_cases_invalid = [
    "abc",
    "",
    None,
]

print("\n2. Testing invalid strings (should return None):")
all_invalid_passed = True
for input_val in test_cases_invalid:
    try:
        result = parse_decimal(input_val)
        passed = result is None
        all_invalid_passed = all_invalid_passed and passed
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"   {status}: parse_decimal({repr(input_val)}) = {result}")
    except Exception as e:
        all_invalid_passed = False
        print(f"   ✗ FAIL: parse_decimal({repr(input_val)}) raised {type(e).__name__}: {e}")

print("\n" + "=" * 50)
if all_valid_passed and all_invalid_passed:
    print("✓ ALL TESTS PASSED")
    print("=" * 50)
    sys.exit(0)
else:
    print("✗ SOME TESTS FAILED")
    print("=" * 50)
    sys.exit(1)
