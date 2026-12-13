"""Test runner script"""
import sys
import subprocess

# Try to run pytest
result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/unit/test_utils.py", "-v"],
    capture_output=True,
    text=True
)

print(result.stdout)
print(result.stderr)
sys.exit(result.returncode)
