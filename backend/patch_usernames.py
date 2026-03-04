"""Patch: Add hackerrank_username column and update platform usernames for all seed users."""
from sqlalchemy import text
from app.database import SessionLocal

db = SessionLocal()

# Add column if not exists (SQLite syntax)
try:
    db.execute(text("ALTER TABLE users ADD COLUMN hackerrank_username VARCHAR(100)"))
    db.commit()
    print("✅ hackerrank_username column added")
except Exception as e:
    db.rollback()
    print(f"Column already exists or error: {e}")

# Update all seed users with platform usernames
updates = [
    ("rajesh@dribble.ai", "rajesh-k-dev", "rajesh_codes", "rajesh_kumar"),
    ("priya@dribble.ai", "priya-ml", "priya_ds", "priya_sharma"),
    ("arjun@dribble.ai", "arjun-patel", "arjun_swe", "arjun_p"),
    ("ananya@dribble.ai", "ananya-dev", "ananya_r", "ananya_reddy"),
    ("vikram@dribble.ai", "vikram-sys", "vikram_core", "vikram_singh"),
]

for email, gh, lc, hr in updates:
    db.execute(text(
        "UPDATE users SET github_username=:gh, leetcode_username=:lc, hackerrank_username=:hr WHERE email=:email"
    ), {"gh": gh, "lc": lc, "hr": hr, "email": email})

db.commit()
db.close()
print("✅ All seed users updated with platform usernames!")
