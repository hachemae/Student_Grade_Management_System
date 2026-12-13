# Setup Instructions

## Prerequisites

1. **Python 3.11 or higher** - Download from [python.org](https://www.python.org/downloads/)
2. **pip** - Should be included with Python installation

## Installation Steps

### 1. Create Virtual Environment

Open a terminal in the project directory and run:

```bash
python -m venv venv
```

### 2. Activate Virtual Environment

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- PySide6 (Qt6 GUI framework)
- SQLAlchemy (Database ORM)
- Pydantic (Data validation)
- pytest (Testing framework)
- Development tools (black, ruff, mypy)

### 4. Verify Installation

Check if all dependencies are installed:

```bash
pip list
```

### 5. Run the Application

```bash
python main.py
```

The application should launch and display the main window.

## First Run

On first run, the application will:
1. Create a `data/` directory
2. Create `student_grades.db` SQLite database
3. Initialize all database tables
4. Display the main window

## Running Tests

To run the test suite:

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_utils.py
```

## Development Tools

### Code Formatting

```bash
black src/ tests/
```

### Linting

```bash
ruff check src/ tests/
```

### Type Checking

```bash
mypy src/
```

## Troubleshooting

### "Module not found" errors

Make sure:
1. Virtual environment is activated
2. Dependencies are installed: `pip install -r requirements.txt`
3. You're in the project root directory

### Database errors

If you encounter database errors:
1. Delete the `data/` directory
2. Restart the application (it will recreate the database)

### Qt/PySide6 errors

If PySide6 fails to install or run:
1. Make sure you have Python 3.11 or higher
2. Try installing PySide6 separately: `pip install PySide6`
3. Check system compatibility

## Project Structure

```
student_grade_management/
├── main.py                 # Application entry point
├── requirements.txt        # Dependencies
├── src/                    # Source code
│   ├── common/            # Shared utilities
│   ├── domain/            # Business logic
│   ├── infrastructure/    # Database layer
│   ├── presentation/      # GUI layer
│   ├── application/       # Service layer
│   └── reports/           # Report generation
├── tests/                 # Test suite
├── data/                  # Application data (created at runtime)
└── docs/                  # Documentation
```

## Next Steps

After successful installation, you can:
1. Explore the main window and menus
2. Wait for Stage 3 (Student Management) to be implemented
3. Review the architecture documentation in `docs/architecture.md`

## Support

For issues or questions, refer to:
- Architecture documentation: `docs/architecture.md`
- README: `README.md`
- Code comments and docstrings
