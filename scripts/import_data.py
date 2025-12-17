#!/usr/bin/env python3
"""
CSV Import Utility for AgriFarma
Imports sample data from CSV files into the database.
"""

import pandas as pd
import os
import sys
from datetime import datetime
from werkzeug.security import generate_password_hash

# Add parent directory to path to import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app, db
from models.user import User, ExpertiseLevel
from models.product import Product
from models.story import Blog


def import_users(csv_path):
    """Import users from CSV"""
    print("Importing users...")
    df = pd.read_csv(csv_path)
    imported_count = 0
    default_password = 'password123'  # Change this in production!

    for _, row in df.iterrows():
        # Check if user already exists
        existing = User.query.filter_by(email=row['email']).first()
        if existing:
            print(f"User {row['email']} already exists, skipping...")
            continue

        try:
            # Parse joined_at date
            joined_at_str = str(row.get('joined_at', ''))
            if joined_at_str and joined_at_str != 'nan':
                try:
                    joined_at = datetime.fromisoformat(joined_at_str.replace('Z', '+00:00'))
                except:
                    joined_at = datetime.utcnow()
            else:
                joined_at = datetime.utcnow()

            user = User(
                name=str(row['name']),
                email=str(row['email']),
                mobile=str(row.get('mobile', '')) if pd.notna(row.get('mobile')) else '',
                location_city=str(row.get('location_city', '')) if pd.notna(row.get('location_city')) else '',
                location_state=str(row.get('location_state', '')) if pd.notna(row.get('location_state')) else '',
                location_country=str(row.get('location_country', '')) if pd.notna(row.get('location_country')) else '',
                profession=str(row.get('profession', '')) if pd.notna(row.get('profession')) else '',
                expertise_level=ExpertiseLevel(str(row.get('expertise_level', 'beginner')).lower()),
                role=str(row.get('role', 'user')).lower(),
                joined_at=joined_at,
                is_active=bool(row.get('is_active', True)) if pd.notna(row.get('is_active')) else True,
                is_approved=bool(row.get('is_approved', False)) if pd.notna(row.get('is_approved')) else False
            )

            # Set password - use default password if not provided
            user.set_password(default_password)

            if pd.notna(row.get('picture_path')):
                user.picture_path = str(row['picture_path'])

            db.session.add(user)
            imported_count += 1
        except Exception as e:
            print(f"Error importing user {row.get('email', 'unknown')}: {e}")
            continue

    db.session.commit()
    print(f"Imported {imported_count} users (default password: {default_password})")


def import_products(csv_path):
    """Import products from CSV"""
    print("Importing products...")
    df = pd.read_csv(csv_path)
    imported_count = 0

    for _, row in df.iterrows():
        # Check if product already exists
        try:
            seller_id = int(row['seller_id'])
            existing = Product.query.filter_by(title=str(row['title']), seller_id=seller_id).first()
            if existing:
                print(f"Product '{row['title']}' already exists, skipping...")
                continue

            # Parse created_at date
            created_at_str = str(row.get('created_at', ''))
            if created_at_str and created_at_str != 'nan':
                try:
                    created_at = datetime.fromisoformat(created_at_str.replace('Z', '+00:00'))
                except:
                    created_at = datetime.utcnow()
            else:
                created_at = datetime.utcnow()

            product = Product(
                title=str(row['title']),
                description=str(row.get('description', '')) if pd.notna(row.get('description')) else '',
                price=float(row['price']),
                quantity=int(row.get('quantity', 0)) if pd.notna(row.get('quantity')) else 0,
                seller_id=seller_id,
                category=str(row.get('category', '')) if pd.notna(row.get('category')) else '',
                created_at=created_at,
                is_active=bool(row.get('is_active', True)) if pd.notna(row.get('is_active')) else True
            )

            # Set images if provided
            if pd.notna(row.get('images')):
                import json
                try:
                    # Try to parse as JSON array
                    images_data = json.loads(str(row['images']))
                    if isinstance(images_data, list):
                        product.set_images(images_data)
                    else:
                        product.set_images([str(row['images'])])
                except:
                    # If not JSON, treat as single image path
                    product.set_images([str(row['images'])])

            db.session.add(product)
            imported_count += 1
        except Exception as e:
            print(f"Error importing product {row.get('title', 'unknown')}: {e}")
            continue

    db.session.commit()
    print(f"Imported {imported_count} products")


def import_blogs(json_path):
    """Import blogs from JSON"""
    print("Importing blogs...")
    import json
    imported_count = 0

    with open(json_path, 'r', encoding='utf-8') as f:
        blogs_data = json.load(f)

    for blog_data in blogs_data:
        try:
            # Check if blog already exists
            existing = Blog.query.filter_by(title=blog_data['title']).first()
            if existing:
                print(f"Blog '{blog_data['title']}' already exists, skipping...")
                continue

            # Parse created_at date
            created_at_str = blog_data.get('created_at', '')
            if created_at_str:
                try:
                    created_at = datetime.fromisoformat(created_at_str.replace('Z', '+00:00'))
                except:
                    created_at = datetime.utcnow()
            else:
                created_at = datetime.utcnow()

            blog = Blog(
                title=blog_data['title'],
                content=blog_data['content'],
                author_id=int(blog_data['author_id']),
                category=blog_data.get('category', ''),
                created_at=created_at,
                is_published=bool(blog_data.get('is_published', False))
            )

            # Set attachments if provided
            if blog_data.get('attachments'):
                blog.set_attachments(blog_data['attachments'])

            db.session.add(blog)
            imported_count += 1
        except Exception as e:
            print(f"Error importing blog {blog_data.get('title', 'unknown')}: {e}")
            continue

    db.session.commit()
    print(f"Imported {imported_count} blogs")


def main():
    """Main import function"""
    print("Starting AgriFarma data import...")
    print("=" * 50)

    with app.app_context():
        # Create all tables
        print("Creating database tables...")
        db.create_all()
        print("Database tables created.")
        print("=" * 50)

        # Import data
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')

        users_csv = os.path.join(data_dir, 'users.csv')
        if os.path.exists(users_csv):
            import_users(users_csv)
        else:
            print(f"Warning: {users_csv} not found")

        products_csv = os.path.join(data_dir, 'products.csv')
        if os.path.exists(products_csv):
            import_products(products_csv)
        else:
            print(f"Warning: {products_csv} not found")

        blogs_json = os.path.join(data_dir, 'blog_data.json')
        if os.path.exists(blogs_json):
            import_blogs(blogs_json)
        else:
            print(f"Warning: {blogs_json} not found")

    print("=" * 50)
    print("Data import completed successfully!")
    print("\nNote: All imported users have default password: password123")
    print("Please change passwords after first login!")


if __name__ == '__main__':
    main()