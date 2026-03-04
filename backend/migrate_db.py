from app.database import engine
from sqlalchemy import text

def migrate():
    with engine.connect() as conn:
        print("Starting manual migration...")
        
        # Add resolution_tasks to risks
        try:
            conn.execute(text('ALTER TABLE risks ADD COLUMN resolution_tasks JSON DEFAULT "[]"'))
            print("Successfully added resolution_tasks to risks")
        except Exception as e:
            print(f"Risks column already exists or error: {e}")
            
        # Add sentiment to chat_history
        try:
            conn.execute(text('ALTER TABLE chat_history ADD COLUMN sentiment VARCHAR(20)'))
            print("Successfully added sentiment to chat_history")
        except Exception as e:
            print(f"ChatHistory column already exists or error: {e}")
            
        # Add waterfall_data to placement_probabilities (if missing)
        try:
            conn.execute(text('ALTER TABLE placement_probabilities ADD COLUMN waterfall_data JSON DEFAULT "{}"'))
            print("Successfully added waterfall_data to placement_probabilities")
        except Exception as e:
            print(f"PlacementProbability column already exists or error: {e}")
            
        conn.commit()
        print("Migration complete.")

if __name__ == "__main__":
    migrate()
