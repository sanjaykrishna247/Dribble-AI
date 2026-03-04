from app.database import SessionLocal
from app.models import Risk, User
import json

db = SessionLocal()
users = db.query(User).all()
print(f"Total Users: {len(users)}")
for u in users:
    risk_count = db.query(Risk).filter(Risk.user_id == u.id).count()
    print(f"User {u.id}: {u.name} - Risks: {risk_count}")
    
sample_risk = db.query(Risk).first()
if sample_risk:
    print(f"Sample Risk ID: {sample_risk.id}")
    print(f"Sample created_at: {sample_risk.created_at}")
    print(f"Sample created_at Type: {type(sample_risk.created_at)}")
else:
    print("No risks found in database.")
