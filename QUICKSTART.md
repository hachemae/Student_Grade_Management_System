# Quick Start Guide

## Setup (5 minutes)

1. **Open terminal** in project directory

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment:**
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Verify setup:**
   ```bash
   python verify_setup.py
   ```

6. **Run application:**
   ```bash
   python main.py
   ```

## What to Expect

After Stage 2, you should see:
- ✅ Main window with menu bar
- ✅ Welcome tab with application title
- ✅ File, Students, Subjects, Grades, Reports, Settings, Help menus
- ✅ Status bar showing "Ready"
- ⚠️ Buttons disabled (will be enabled in later stages)

## Current Stage: Stage 2 Completed

**What's working:**
- Application launches
- Database initializes
- Main window displays
- Basic UI structure

**What's coming in Stage 3:**
- Add/edit students
- Student list table
- Search functionality
- Student validation

## Running Tests

```bash
# All tests
pytest

# With coverage
pytest --cov=src --cov-report=html

# Specific test
pytest tests/unit/test_utils.py -v
```

## Project Files

| File | Purpose |
|------|---------|
| `main.py` | Application entry point |
| `verify_setup.py` | Setup verification script |
| `SETUP.md` | Detailed setup instructions |
| `PROGRESS.md` | Development progress tracker |
| `README.md` | Project overview |

## Directory Structure

```
src/
├── common/          # Utilities (logger, exceptions, constants)
├── domain/          # Business logic (grading systems, calculations)
├── infrastructure/  # Database (models, repositories)
├── presentation/    # GUI (windows, dialogs, widgets)
├── application/     # Services (orchestration layer)
└── reports/         # Report generation

tests/
├── unit/           # Unit tests
└── integration/    # Integration tests
```

## Need Help?

1. **Setup issues?** → See `SETUP.md`
2. **Architecture questions?** → See `docs/architecture.md`
3. **Progress tracking?** → See `PROGRESS.md`
4. **Detailed README?** → See `README.md`

## Next Steps

After confirming the application runs:
1. Review the main window UI
2. Check the database file created in `data/student_grades.db`
3. Explore the code structure
4. Ready for Stage 3 implementation

---

**Stage 2 Complete** ✅ | **Stage 3 Ready** 🚀
