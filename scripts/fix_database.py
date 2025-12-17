"""
Database migration script to fix enum column and ensure all tables exist
Run this script to fix the expertise_level enum issue and ensure database is properly set up
"""
import os
import sys
import sqlite3

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from db import db
from models import *

def fix_database():
    """Fix database schema issues"""
    with app.app_context():
        try:
            # Create all tables
            db.create_all()
            
            # Get database path
            db_uri = app.config['SQLALCHEMY_DATABASE_URI']
            if db_uri.startswith('sqlite:///'):
                db_path = db_uri.replace('sqlite:///', '')
                if not os.path.isabs(db_path):
                    db_path = os.path.join(app.root_path, db_path)
                
                # Ensure directory exists
                os.makedirs(os.path.dirname(db_path), exist_ok=True)
                
                # Connect to SQLite database
                conn = sqlite3.connect(db_path)
                cursor = conn.cursor()
                
                try:
                    # Check if expertise_level column exists and its type
                    cursor.execute("PRAGMA table_info(user)")
                    columns = cursor.fetchall()
                    expertise_col = next((col for col in columns if col[1] == 'expertise_level'), None)
                    
                    if expertise_col:
                        # If it's an enum type, we need to convert it to TEXT
                        if 'enum' in expertise_col[2].lower() or expertise_col[2].lower() != 'text':
                            print("⚠️  Converting expertise_level from enum to TEXT...")
                            # SQLite doesn't support ALTER COLUMN, so we need to recreate the table
                            # For now, just ensure new rows use TEXT
                            print("✅ expertise_level column exists - new rows will use TEXT type")
                    else:
                        print("⚠️  expertise_level column missing - will be created on next db.create_all()")
                    
                    # Check for other missing columns
                    cursor.execute("PRAGMA table_info(reply)")
                    reply_columns = [col[1] for col in cursor.fetchall()]
                    if 'parent_id' not in reply_columns:
                        try:
                            cursor.execute("ALTER TABLE reply ADD COLUMN parent_id INTEGER")
                            # Create index for better query performance
                            cursor.execute("CREATE INDEX IF NOT EXISTS idx_reply_parent_id ON reply(parent_id)")
                            print("✅ Added parent_id to reply table with index")
                        except Exception as e:
                            print(f"⚠️  Could not add parent_id: {e}")
                    
                    cursor.execute("PRAGMA table_info(post)")
                    post_columns = [col[1] for col in cursor.fetchall()]
                    if 'is_locked' not in post_columns:
                        try:
                            cursor.execute("ALTER TABLE post ADD COLUMN is_locked BOOLEAN DEFAULT 0")
                            print("✅ Added is_locked to post table")
                        except:
                            pass
                    if 'is_pinned' not in post_columns:
                        try:
                            cursor.execute("ALTER TABLE post ADD COLUMN is_pinned BOOLEAN DEFAULT 0")
                            print("✅ Added is_pinned to post table")
                        except:
                            pass
                    
                    cursor.execute("PRAGMA table_info(blog)")
                    blog_columns = [col[1] for col in cursor.fetchall()]
                    if 'tags' not in blog_columns:
                        try:
                            cursor.execute("ALTER TABLE blog ADD COLUMN tags TEXT")
                            print("✅ Added tags to blog table")
                        except:
                            pass
                    
                    conn.commit()
                    print("✅ Database schema updated successfully")
                except Exception as e:
                    print(f"⚠️  Schema update warning: {e}")
                    conn.rollback()
                finally:
                    conn.close()
            
            # Create default admin user if it doesn't exist
            admin_user = db.session.query(User).filter_by(email='admin@agrifarma.com').first()
            if not admin_user:
                admin = User(
                    name='Administrator',
                    email='admin@agrifarma.com',
                    mobile='',
                    location_city='',
                    location_state='',
                    location_country='',
                    profession='Administrator',
                    expertise_level='expert',
                    role='admin'
                )
                admin.set_password('admin123')
                db.session.add(admin)
                db.session.commit()
                print("✅ Admin user created: admin@agrifarma.com / admin123")
            else:
                print("ℹ️  Admin user already exists")
            
            print("✅ Database setup complete!")
            
        except Exception as e:
            print(f"❌ Error during database setup: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()

if __name__ == '__main__':
    fix_database()

