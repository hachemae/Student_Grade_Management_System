"""Test Stage 3 - Student Management"""

from src.infrastructure.database.connection import initialize_database, get_db_manager
from src.application.student_service import StudentService

print("=" * 60)
print("Stage 3 - Student Management Test")
print("=" * 60)

# Initialize database
print("\n1. Initializing database...")
initialize_database()
print("✓ Database initialized")

# Get service
print("\n2. Creating student service...")
db_manager = get_db_manager()
session = db_manager.get_session()
service = StudentService(session)
print("✓ Service created")

# Test 1: Add student
print("\n3. Test: Add Student")
try:
    student = service.create_student(
        student_id_num="2024-TEST-001",
        first_name="Test",
        last_name="Student",
        course="Computer Science",
        year_level=4,
        status="ACTIVE"
    )
    print(f"✓ Added student: {student.student_id_num} - {student.first_name} {student.last_name}")
except Exception as e:
    print(f"✗ Failed to add student: {e}")

# Test 2: Get all students
print("\n4. Test: Get All Students")
try:
    students = service.get_all_students()
    print(f"✓ Found {len(students)} students")
    for s in students:
        print(f"  - {s.student_id_num}: {s.first_name} {s.last_name} ({s.status})")
except Exception as e:
    print(f"✗ Failed to get students: {e}")

# Test 3: Search student
print("\n5. Test: Search Students")
try:
    results = service.search_students("Test")
    print(f"✓ Search for 'Test' found {len(results)} results")
    for s in results:
        print(f"  - {s.student_id_num}: {s.first_name} {s.last_name}")
except Exception as e:
    print(f"✗ Failed to search: {e}")

# Test 4: Duplicate check
print("\n6. Test: Duplicate Student ID Prevention")
try:
    service.create_student(
        student_id_num="2024-TEST-001",  # Same ID
        first_name="Duplicate",
        last_name="Test",
        status="ACTIVE"
    )
    print("✗ Should have rejected duplicate ID!")
except Exception as e:
    print(f"✓ Correctly rejected duplicate: {e}")

# Test 5: Validation
print("\n7. Test: Validation (Empty Name)")
try:
    service.create_student(
        student_id_num="2024-TEST-002",
        first_name="",  # Empty
        last_name="Test",
        status="ACTIVE"
    )
    print("✗ Should have rejected empty first name!")
except Exception as e:
    print(f"✓ Correctly rejected invalid data: {e}")

print("\n" + "=" * 60)
print("✅ Stage 3 Tests Complete!")
print("=" * 60)
print("\nTo test the GUI:")
print("  python main.py")
print("\nThen:")
print("  1. Click 'Students' tab")
print("  2. Click '+ Add Student' button")
print("  3. Fill in the form and save")
print("  4. Try editing and deleting students")
print("=" * 60)

session.close()
