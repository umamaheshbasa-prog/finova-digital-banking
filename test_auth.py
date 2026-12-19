
from database import init_db
from auth import register_user, login_user

# Initialize database
init_db()

# Register user
success, message = register_user(
    "Test User",
    "test@example.com",
    "Test@12345"
)

print("Registration:", message)

# Login user
success, result = login_user(
    "test@example.com",
    "Test@12345"
)

if success:
    print("Login successful!")
    print("Username:", result["username"])
    print("Email:", result["email"])
else:
    print("Login failed:", result)
