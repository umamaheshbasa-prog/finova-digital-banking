
import hashlib
import hmac
import secrets
from database import create_user, get_user_by_email


# Secure password hashing
def hash_password(password):

    salt = secrets.token_bytes(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        600000
    )

    return salt.hex() + ":" + password_hash.hex()


# Verify password
def verify_password(password, stored_hash):

    try:
        salt_hex, hash_hex = stored_hash.split(":")

        salt = bytes.fromhex(salt_hex)

        new_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            600000
        )

        return hmac.compare_digest(
            new_hash.hex(),
            hash_hex
        )

    except (ValueError, TypeError):
        return False


# Register new user
def register_user(username, email, password):

    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "All fields are required."

    if "@" not in email or "." not in email.split("@")[-1]:
        return False, "Enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash = hash_password(password)

    success = create_user(
        username,
        email,
        password_hash
    )

    if success:
        return True, "Registration successful!"

    return False, "Email already registered."


# Login user
def login_user(email, password):

    email = email.strip().lower()

    if not email or not password:
        return False, "Enter email and password."

    user = get_user_by_email(email)

    if user and verify_password(
        password,
        user["password_hash"]
    ):
        return True, user

    return False, "Invalid email or password."
