"""Test SQLite authentication system"""
from database import get_database

db = get_database()

print("=== SQLite Authentication Test ===\n")

# Test 1: List all users
print("1. Users in database:")
users = db.get_all_users()
for user in users:
    print(f"   - {user['username']} (role: {user['role']}, email: {user.get('email', 'N/A')})")

# Test 2: Authenticate admin
print("\n2. Testing admin login:")
user = db.authenticate_user('admin', 'admin')
if user:
    print(f"   [SUCCESS] Login successful!")
    print(f"   User: {user['username']} (role: {user['role']})")
else:
    print("   [FAILED] Login failed")

# Test 3: Test wrong password
print("\n3. Testing wrong password:")
user = db.authenticate_user('admin', 'wrongpassword')
if user:
    print("   [ERROR] Login should have failed!")
else:
    print("   [SUCCESS] Correctly rejected wrong password")

# Test 4: Create a test user
print("\n4. Creating test user:")
try:
    user_id = db.create_user('testuser', 'testpass123', role='analyst', email='test@example.com')
    print(f"   [SUCCESS] Test user created (ID: {user_id})")
    
    # Test login with new user
    user = db.authenticate_user('testuser', 'testpass123')
    if user:
        print(f"   [SUCCESS] Test user login successful!")
    else:
        print("   [FAILED] Test user login failed")
except Exception as e:
    print(f"   Note: {e}")

print("\n=== All tests complete ===")

