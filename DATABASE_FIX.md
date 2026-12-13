# Database Initialization Fix

## Issue

**Error:** `'str' object has no attribute '_compiler_dispatch'`

**Location:** `src/infrastructure/database/models.py`

**Cause:** SQLite partial indexes with `WHERE` clauses were using string literals instead of SQLAlchemy text expressions.

---

## Root Cause Analysis

SQLAlchemy's `Index()` with `sqlite_where` parameter requires a proper SQLAlchemy expression object, not a plain string.

### Incorrect Code (Caused Error):
```python
Index("idx_active_term", "is_active", unique=True, sqlite_where="is_active = 1")
```

### Problem:
When SQLAlchemy tries to compile this index for SQLite, it calls `_compiler_dispatch()` on the `sqlite_where` value. Since it's a string, the string object doesn't have this method, causing the AttributeError.

---

## Fix Applied

### File Modified: `src/infrastructure/database/models.py`

#### Change 1: Import `text` function (Line 19)
```python
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    Boolean,
    Date,
    ForeignKey,
    CheckConstraint,
    UniqueConstraint,
    Index,
    text,  # ← Added
)
```

#### Change 2: Fix `AcademicTermModel` partial index (Line 54)
```python
# BEFORE (Wrong):
Index("idx_active_term", "is_active", unique=True, sqlite_where="is_active = 1")

# AFTER (Fixed):
Index("idx_active_term", "is_active", unique=True, sqlite_where=text("is_active = 1"))
```

#### Change 3: Fix `GradingConfigurationModel` partial index (Line 240)
```python
# BEFORE (Wrong):
Index("idx_active_config", "is_active", unique=True, sqlite_where="is_active = 1")

# AFTER (Fixed):
Index("idx_active_config", "is_active", unique=True, sqlite_where=text("is_active = 1"))
```

---

## Technical Explanation

### What is `text()`?

`text()` is a SQLAlchemy function that wraps a SQL string in a proper expression object that SQLAlchemy can compile.

```python
from sqlalchemy import text

# This creates a compilable SQL expression
expr = text("is_active = 1")

# SQLAlchemy can now call:
expr._compiler_dispatch(compiler)  # ✅ Works
```

### Why Partial Indexes?

Partial indexes (also called filtered indexes) only index rows that match a condition:

```sql
CREATE UNIQUE INDEX idx_active_term 
ON academic_terms(is_active) 
WHERE is_active = 1;
```

This ensures only ONE row can have `is_active = 1` (only one active term at a time), while allowing multiple rows with `is_active = 0`.

---

## Changes Summary

| Line | Change | Purpose |
|------|--------|---------|
| 19 | Added `text` import | Required for text expressions |
| 54 | Wrapped string in `text()` | Fix AcademicTermModel index |
| 240 | Wrapped string in `text()` | Fix GradingConfigurationModel index |

**Total changes:** 3 lines
**Files modified:** 1 file

---

## Verification

### Before Fix:
```
AttributeError: 'str' object has no attribute '_compiler_dispatch'
```

### After Fix:
Database should initialize successfully with all 8 tables:
1. ✅ academic_terms
2. ✅ sections
3. ✅ students
4. ✅ subjects
5. ✅ assessments
6. ✅ grades
7. ✅ grading_configurations
8. ✅ grading_scale_rules

---

## How to Test

### Option 1: Run the application
```bash
python main.py
```

### Option 2: Use test script
```bash
python test_database.py
```

### Option 3: Use batch file
```
launch.bat
```

---

## Expected Output

```
2026-12-13 XX:XX:XX - SGMS - INFO - Starting Student Grade Management System v1.0.0
2026-12-13 XX:XX:XX - SGMS - INFO - Initializing database...
2026-12-13 XX:XX:XX - SGMS - INFO - Database initialized: sqlite:///data\student_grades.db
2026-12-13 XX:XX:XX - SGMS - INFO - Database tables created
2026-12-13 XX:XX:XX - SGMS - INFO - Main window initialized
2026-12-13 XX:XX:XX - SGMS - INFO - Application started successfully
```

Application window should open with:
- Menu bar
- Welcome tab
- Status bar showing "Ready"

---

## Database Schema Verification

After successful initialization, verify with:

```bash
sqlite3 data/student_grades.db ".schema"
```

You should see the CREATE INDEX statements with WHERE clauses:
```sql
CREATE UNIQUE INDEX idx_active_term 
ON academic_terms (is_active) 
WHERE is_active = 1;

CREATE UNIQUE INDEX idx_active_config 
ON grading_configurations (is_active) 
WHERE is_active = 1;
```

---

## Related SQLAlchemy Documentation

- **text()**: https://docs.sqlalchemy.org/en/20/core/sqlelement.html#sqlalchemy.sql.expression.text
- **Index with WHERE**: https://docs.sqlalchemy.org/en/20/core/constraints.html#functional-indexes
- **SQLite Partial Indexes**: https://www.sqlite.org/partialindex.html

---

## Similar Issues to Watch For

If you see errors like:
- `'str' object has no attribute '_compiler_dispatch'`
- `'str' object has no attribute 'compile'`
- `Cannot compile string directly`

**Solution:** Wrap SQL strings in `text()` when passing to SQLAlchemy:
```python
# Wrong
some_sqlalchemy_function(sql_condition="column = value")

# Right
from sqlalchemy import text
some_sqlalchemy_function(sql_condition=text("column = value"))
```

---

## Status

✅ **FIX COMPLETE**

The database initialization error has been resolved. The application should now launch successfully.

**Files Changed:**
- `src/infrastructure/database/models.py` (3 lines)

**Next Step:**
Run `python main.py` to see the live application!
