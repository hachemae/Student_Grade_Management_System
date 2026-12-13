# ⚠️ PYTHON INSTALLATION REQUIRED

## You need to install Python before running this application.

---

## 🔽 **Download Python**

### **Option 1: Official Python.org (Recommended)**

1. **Go to:** https://www.python.org/downloads/
2. **Click:** "Download Python 3.12.x" (or latest 3.11+)
3. **Run the installer**
4. **✅ IMPORTANT: Check "Add Python 3.12 to PATH"** ← Don't skip this!
5. **Click:** "Install Now"
6. **Wait for completion**
7. **Restart PowerShell**

### **Option 2: Microsoft Store (Quick)**

1. Open **Microsoft Store**
2. Search: **"Python 3.12"** or **"Python 3.11"**
3. Click **Install**
4. Wait for installation
5. Restart PowerShell

---

## ✅ **Verify Installation**

After installing Python, open a **NEW** PowerShell window and run:

```powershell
python --version
```

You should see:
```
Python 3.12.0
```

If you see this, Python is installed correctly!

---

## 🚀 **Then Run the Application**

Once Python is installed, run this in PowerShell:

```powershell
.\setup_and_run.ps1
```

Or run step by step:

```powershell
# 1. Create virtual environment
python -m venv venv

# 2. Activate it
.\venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run application
python main.py
```

---

## 🆘 **Troubleshooting**

### "Python was not found"
- ✅ Make sure you checked "Add Python to PATH" during installation
- ✅ Restart PowerShell after installing Python
- ✅ Try using `py` instead of `python`

### "Execution Policy" error when activating venv
Run this in PowerShell (as Administrator):
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then try again:
```powershell
.\venv\Scripts\Activate.ps1
```

### "pip not found"
After installing Python, pip should be included. Try:
```powershell
python -m pip --version
```

If that works, use `python -m pip install -r requirements.txt` instead.

---

## 📋 **System Requirements**

- **Operating System:** Windows 10/11
- **Python:** 3.11 or higher
- **RAM:** 2GB minimum (4GB recommended)
- **Disk Space:** 500MB for Python + dependencies
- **Screen Resolution:** 1024x768 minimum

---

## 🎯 **Quick Links**

- **Python Official:** https://www.python.org/downloads/
- **Python 3.12 Direct:** https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe
- **Python 3.11 Direct:** https://www.python.org/ftp/python/3.11.6/python-3.11.6-amd64.exe

---

## ✨ **After Installation**

Once Python is installed, you can:

1. Run `.\setup_and_run.ps1` to automatically set up everything
2. Or follow the manual steps in SETUP.md
3. Or use the QUICKSTART.md guide

The application will:
- Create a virtual environment
- Install all required packages (PySide6, SQLAlchemy, etc.)
- Launch the Student Grade Management System

---

**Need help? Check SETUP.md for detailed instructions.**
