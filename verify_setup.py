"""
Verification script to check if the project is set up correctly.
Run this before starting the main application.
"""

import sys
from pathlib import Path


def check_python_version():
    """Check if Python version is 3.11 or higher"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print(f"❌ Python 3.11+ required, found {version.major}.{version.minor}")
        return False
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    return True


def check_dependencies():
    """Check if required dependencies are installed"""
    dependencies = {
        "PySide6": "PySide6",
        "SQLAlchemy": "sqlalchemy",
        "Pydantic": "pydantic",
        "pytest": "pytest",
    }

    all_installed = True
    for name, module in dependencies.items():
        try:
            __import__(module)
            print(f"✓ {name} installed")
        except ImportError:
            print(f"❌ {name} not installed")
            all_installed = False

    return all_installed


def check_project_structure():
    """Check if project structure is correct"""
    required_paths = [
        "src/common",
        "src/domain",
        "src/infrastructure",
        "src/presentation",
        "src/application",
        "tests/unit",
        "tests/integration",
    ]

    all_exist = True
    for path in required_paths:
        if Path(path).exists():
            print(f"✓ {path}/ exists")
        else:
            print(f"❌ {path}/ missing")
            all_exist = False

    return all_exist


def check_imports():
    """Check if main modules can be imported"""
    modules = [
        "src.common.constants",
        "src.common.exceptions",
        "src.common.utils",
        "src.domain.grading.grading_enums",
        "src.infrastructure.database.connection",
        "src.infrastructure.database.models",
    ]

    all_imported = True
    for module in modules:
        try:
            __import__(module)
            print(f"✓ {module} imports successfully")
        except Exception as e:
            print(f"❌ {module} import failed: {e}")
            all_imported = False

    return all_imported


def main():
    """Run all verification checks"""
    print("=" * 60)
    print("Student Grade Management System - Setup Verification")
    print("=" * 60)
    print()

    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Project Structure", check_project_structure),
        ("Module Imports", check_imports),
    ]

    results = []
    for name, check_func in checks:
        print(f"\nChecking {name}...")
        print("-" * 60)
        result = check_func()
        results.append((name, result))

    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)

    all_passed = True
    for name, result in results:
        status = "✓ PASS" if result else "❌ FAIL"
        print(f"{name}: {status}")
        if not result:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\n✓ All checks passed! You can run the application with:")
        print("  python main.py")
    else:
        print("\n❌ Some checks failed. Please:")
        print("  1. Activate your virtual environment")
        print("  2. Run: pip install -r requirements.txt")
        print("  3. Run this script again")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
