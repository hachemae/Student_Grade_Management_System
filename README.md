# Student Grade Management System

A professional desktop application for managing student records, grades, and academic performance evaluation.

## Features

- **Dual Grading System Support:**
  - Percentage-Based Grading (0-100)
  - College Numerical Grading (1.00-5.00)
  
- **Student Management:** Add, edit, search, and manage student records
- **Subject Management:** Configure subjects with credits and assessments
- **Grade Entry:** Enter and validate grades with support for weighted assessments
- **GWA Calculation:** Automatic credit-weighted General Weighted Average calculation
- **Academic Evaluation:** Automatic pass/fail/conditional status determination
- **Reports:** Individual student reports and class summary reports
- **Ranking:** Student ranking with proper tie handling

## Technology Stack

- **Language:** Python 3.11+
- **GUI Framework:** PySide6 (Qt6)
- **Database:** SQLite with SQLAlchemy ORM
- **Validation:** Pydantic
- **Testing:** pytest

## Installation

### Prerequisites

- **Python 3.11 or 3.12** (3.12 recommended)
  - Download from: https://www.python.org/downloads/
  - ⚠️ During installation: Check "Add Python to PATH"
- pip package manager (included with Python)

### Setup

1. Clone or extract the project
2. Create a virtual environment:
   ```bash
   python -m venv venv
   ```
3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the application:
```bash
python main.py
```

## Project Structure

```
student_grade_management/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
├── src/                    # Source code
│   ├── presentation/       # GUI layer
│   ├── application/        # Service layer
│   ├── domain/            # Business logic
│   ├── infrastructure/    # Database and repositories
│   ├── common/            # Shared utilities
│   └── reports/           # Report generation
├── tests/                 # Test suite
├── docs/                  # Documentation
└── data/                  # Application data (created at runtime)
```

## Development

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test category
pytest tests/unit/
pytest tests/integration/
```

### Code Quality

```bash
# Format code
black src/

# Lint code
ruff check src/
```

## Documentation

- [Architecture Documentation](docs/architecture.md)
- [Grading Systems Specification](docs/grading_systems.md)
- [Database Schema](docs/database_schema.md)
- [User Guide](docs/user_guide.md)
- [Developer Guide](docs/developer_guide.md)

## License

Educational project - All rights reserved.

## Author

Developed as a professional Student Grade Management System.

## Version

Version 1.0.0 - Initial Release
