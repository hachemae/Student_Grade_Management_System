# Visual Preview - Student Grade Management System

## Application Launch Preview

---

## Main Window Layout

```
┌────────────────────────────────────────────────────────────────────────┐
│ Student Grade Management System v1.0.0                            ☐ ⊗ │
├────────────────────────────────────────────────────────────────────────┤
│ File  Students  Subjects  Grades  Reports  Settings  Help             │
├────────────────────────────────────────────────────────────────────────┤
│                                                                        │
│  ┌──────────────────────────────────────────────────────────────┐    │
│  │ [Welcome]  Students  Subjects  Grades  Reports               │    │
│  ├──────────────────────────────────────────────────────────────┤    │
│  │                                                              │    │
│  │                                                              │    │
│  │          Student Grade Management System                     │    │
│  │                                                              │    │
│  │                   Version 1.0.0                              │    │
│  │                                                              │    │
│  │     A professional desktop application for managing          │    │
│  │     student records, grades, and academic performance.       │    │
│  │                                                              │    │
│  │                                                              │    │
│  │                                                              │    │
│  │     ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │    │
│  │     │ Add Student  │  │ Enter Grades │  │ View Reports │   │    │
│  │     │  (disabled)  │  │  (disabled)  │  │  (disabled)  │   │    │
│  │     └──────────────┘  └──────────────┘  └──────────────┘   │    │
│  │                                                              │    │
│  │                                                              │    │
│  │          Use the menu bar above to access different         │    │
│  │                       modules.                               │    │
│  │                                                              │    │
│  │                                                              │    │
│  └──────────────────────────────────────────────────────────────┘    │
│                                                                        │
├────────────────────────────────────────────────────────────────────────┤
│ Ready                                                                  │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Menu Bar Structure

### File Menu
```
┌─────────────┐
│ File        │
├─────────────┤
│ Exit   Ctrl+Q│
└─────────────┘
```

### Students Menu (Stage 3+)
```
┌─────────────────┐
│ Students        │
├─────────────────┤
│ Add Student...  │
│ View Students   │
│ Search...       │
│ ───────────     │
│ Import Students │
│ Export Students │
└─────────────────┘
```

### Subjects Menu (Stage 4+)
```
┌─────────────────┐
│ Subjects        │
├─────────────────┤
│ Add Subject...  │
│ View Subjects   │
│ Manage Credits  │
└─────────────────┘
```

### Grades Menu (Stage 5+)
```
┌──────────────────┐
│ Grades           │
├──────────────────┤
│ Enter Grades...  │
│ View All Grades  │
│ Calculate GWA    │
└──────────────────┘
```

### Reports Menu (Stage 9+)
```
┌───────────────────────┐
│ Reports               │
├───────────────────────┤
│ Individual Report...  │
│ Class Summary...      │
│ Student Rankings...   │
│ ───────────           │
│ Print Preview         │
│ Export to PDF         │
└───────────────────────┘
```

### Settings Menu (Stage 6+)
```
┌──────────────────────────┐
│ Settings                 │
├──────────────────────────┤
│ Grading Configuration... │
│ Academic Terms...        │
│ Sections...              │
│ ───────────              │
│ Preferences              │
└──────────────────────────┘
```

### Help Menu
```
┌─────────────┐
│ Help        │
├─────────────┤
│ About       │
└─────────────┘
```

---

## Color Scheme

**Current Theme: Modern Blue & Gray**

- **Primary Blue:** #2196F3 (Buttons, accents)
- **Dark Blue:** #1976D2 (Button hover)
- **Light Blue:** #E3F2FD (Selection, highlights)
- **Gray Background:** #F5F5F5
- **White:** #FFFFFF (Content areas)
- **Dark Gray:** #757575 (Secondary elements)
- **Border Gray:** #E0E0E0

---

## Typography

- **Headers:** Bold, larger font
- **Body Text:** Regular, readable size
- **Menu Items:** Standard system font
- **Tables:** Monospace for numbers

---

## About Dialog Preview

```
┌─────────────────────────────────────────────────────┐
│ About Student Grade Management System          ⊗   │
├─────────────────────────────────────────────────────┤
│                                                     │
│    Student Grade Management System                  │
│                                                     │
│    Version 1.0.0                                    │
│                                                     │
│    A professional desktop application for managing  │
│    student records, grades, and academic            │
│    performance evaluation.                          │
│                                                     │
│    Features:                                        │
│    • Dual grading system support (Percentage and    │
│      College Numerical)                             │
│    • Student and subject management                 │
│    • Grade entry and GWA calculation                │
│    • Academic performance evaluation                │
│    • Comprehensive reporting                        │
│                                                     │
│    © 2024 SGMS Development Team                     │
│                                                     │
│                        ┌──────┐                     │
│                        │  OK  │                     │
│                        └──────┘                     │
└─────────────────────────────────────────────────────┘
```

---

## Exit Confirmation Dialog

```
┌──────────────────────────────────────┐
│ Confirm Exit                    ⊗   │
├──────────────────────────────────────┤
│                                      │
│  ⚠  Are you sure you want to exit?  │
│                                      │
│                                      │
│      ┌─────┐          ┌─────┐       │
│      │ Yes │          │ No  │       │
│      └─────┘          └─────┘       │
│                                      │
└──────────────────────────────────────┘
```

---

## Status Bar States

**Ready:**
```
┌─────────────────────────────────────────────────────┐
│ Ready                                               │
└─────────────────────────────────────────────────────┘
```

**Loading:**
```
┌─────────────────────────────────────────────────────┐
│ Loading students...                                 │
└─────────────────────────────────────────────────────┘
```

**Success:**
```
┌─────────────────────────────────────────────────────┐
│ Student saved successfully                          │
└─────────────────────────────────────────────────────┘
```

**Error:**
```
┌─────────────────────────────────────────────────────┐
│ Error: Duplicate student ID                         │
└─────────────────────────────────────────────────────┘
```

---

## Future Tab Previews (Coming in Later Stages)

### Students Tab (Stage 3)
```
┌──────────────────────────────────────────────────────────┐
│ [Welcome]  [Students]  Subjects  Grades  Reports        │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Search: [_____________]  [🔍 Search]   [+ Add Student] │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ ID        │ Name           │ Course    │ Year │ ✓ │ │
│  ├────────────────────────────────────────────────────┤ │
│  │ 2024-001  │ Smith, Alice   │ CS        │ 4    │ ● │ │
│  │ 2024-002  │ Johnson, Bob   │ IT        │ 3    │ ● │ │
│  │ 2024-003  │ Williams, C.   │ CS        │ 4    │ ● │ │
│  │           │                │           │      │   │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  Total Students: 3                      [Edit] [Delete] │
└──────────────────────────────────────────────────────────┘
```

### Grades Tab (Stage 5)
```
┌──────────────────────────────────────────────────────────┐
│ Welcome  Students  Subjects  [Grades]  Reports          │
├──────────────────────────────────────────────────────────┤
│                                                          │
│  Student: [Alice Smith (2024-001)         ▼]            │
│  Subject: [Introduction to Programming    ▼]            │
│                                                          │
│  ┌────────────────────────────────────────────────────┐ │
│  │ Assessment    │ Weight │ Max Score │ Grade │ Date  │ │
│  ├────────────────────────────────────────────────────┤ │
│  │ Quiz 1        │ 10%    │ 100       │ 95    │ 10/01│ │
│  │ Midterm Exam  │ 30%    │ 100       │ 88    │ 10/15│ │
│  │ Final Project │ 40%    │ 100       │ 92    │ 11/20│ │
│  │ Final Exam    │ 20%    │ 100       │       │      │ │
│  └────────────────────────────────────────────────────┘ │
│                                                          │
│  Final Grade: 91.00                     [Save] [Cancel] │
└──────────────────────────────────────────────────────────┘
```

---

## Button Styles

**Primary Button (Enabled):**
```
┌──────────────┐
│ Add Student  │  ← Blue background, white text
└──────────────┘
```

**Primary Button (Disabled):**
```
┌──────────────┐
│ Add Student  │  ← Gray background, light text
└──────────────┘
```

**Success Button:**
```
┌──────────────┐
│    Save      │  ← Green background
└──────────────┘
```

**Danger Button:**
```
┌──────────────┐
│   Delete     │  ← Red background
└──────────────┘
```

**Secondary Button:**
```
┌──────────────┐
│   Cancel     │  ← Gray background
└──────────────┘
```

---

## Window Sizing

- **Minimum Width:** 1024 pixels
- **Minimum Height:** 768 pixels
- **Default Size:** Maximized to screen
- **Resizable:** Yes
- **Responsive:** Layout adjusts to window size

---

## To See the Live Preview

### Option 1: Quick Install & Run
```bash
# Double-click this file in Windows Explorer:
install_and_run.bat
```

### Option 2: Manual Steps
```bash
# 1. Open terminal in project directory
# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run application
python main.py
```

### Option 3: Use Verification Script First
```bash
# Verify setup
python verify_setup.py

# If all checks pass, run:
python main.py
```

---

## What You'll See on First Run

1. **Window opens** - Main application window appears
2. **Menu bar** - All menus visible at top
3. **Welcome tab** - Current active tab
4. **Buttons disabled** - Will be enabled in Stage 3
5. **Status bar** - Shows "Ready"
6. **Console output** - Logging information
7. **Database created** - `data/student_grades.db` file appears

---

## Expected Console Output

```
2024-01-XX XX:XX:XX - SGMS - INFO - Starting Student Grade Management System v1.0.0
2024-01-XX XX:XX:XX - SGMS - INFO - Initializing database...
2024-01-XX XX:XX:XX - SGMS - INFO - Database initialized: sqlite:///data/student_grades.db
2024-01-XX XX:XX:XX - SGMS - INFO - Database tables created
2024-01-XX XX:XX:XX - SGMS - INFO - Main window initialized
2024-01-XX XX:XX:XX - SGMS - INFO - Application started successfully
```

---

## Files Created After First Run

```
data/
├── student_grades.db       ← SQLite database (empty)
└── student_grades.db-journal (temporary)

logs/
└── sgms_YYYYMMDD.log      ← Application log file
```

---

**Ready to see it live? Run:** `install_and_run.bat` **or** `python main.py`
