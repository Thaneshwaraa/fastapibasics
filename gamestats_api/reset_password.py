"""Reset a user's password.

Usage (from the gamestats_api folder, venv active):
    python reset_password.py Thanesh
    python reset_password.py Paul
"""
import getpass
import sys

from app.database.connection import SessionLocal
from app.models.user import RefreshToken, User
from app.utilis.security import hash_password


def reset_password(username: str, new_password: str) -> bool:
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.username == username).first()
        if not user:
            return False
        user.password_hash = hash_password(new_password)
        # sign the user out everywhere: revoke their refresh tokens
        db.query(RefreshToken).filter(RefreshToken.username == username).update({"revoked": True})
        db.commit()
        return True
    finally:
        db.close()


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python reset_password.py <username>")
    name = sys.argv[1]
    pw = getpass.getpass(f"New password for {name} (8-72 chars): ")
    if not 8 <= len(pw) <= 72:
        sys.exit("Password must be 8-72 characters.")
    if pw != getpass.getpass("Repeat password: "):
        sys.exit("Passwords do not match.")
    if reset_password(name, pw):
        print(f"Password updated for {name}.")
    else:
        sys.exit(f"No user named '{name}' (usernames are case-sensitive).")
