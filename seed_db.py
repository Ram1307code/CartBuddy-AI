#!/usr/bin/env python
"""
Script to seed demo data into the CartBuddy AI database.
Creates demo admin and user accounts, and sample products.
"""

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app import models
from app.auth import hash_password

def seed_data():
    # Create all tables first
    models.Base.metadata.create_all(bind=engine)
    print("✓ Created database tables")
    
    db = SessionLocal()
    
    try:
        # Clear existing data (optional, tables are fresh)
        try:
            db.query(models.Cart).delete()
            db.query(models.Order).delete()
            db.query(models.Product).delete()
            db.query(models.User).delete()
            db.commit()
            print("✓ Cleared existing data")
        except:
            pass
        
        # Create admin user
        admin = models.User(
            name="AdminUser",
            email="admin@example.com",
            password=hash_password("admin123"),
            is_admin=True
        )
        db.add(admin)
        print("✓ Created admin user (admin@example.com / admin123)")
        
        # Create regular user
        user = models.User(
            name="JohnDoe",
            email="user@example.com",
            password=hash_password("user123"),
            is_admin=False
        )
        db.add(user)
        print("✓ Created demo user (user@example.com / user123)")
        db.commit()
        
        # Create sample products
        products = [
            models.Product(
                name="Running Shoes",
                price=89.99,
                category="Footwear",
                image_url="https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=500&h=500&fit=crop",
                quantity=25
            ),
            models.Product(
                name="Athletic Socks",
                price=12.99,
                category="Footwear",
                image_url="https://images.unsplash.com/photo-1587427633856-cd8166cef74d?w=500&h=500&fit=crop",
                quantity=50
            ),
            models.Product(
                name="Wireless Earbuds",
                price=129.99,
                category="Electronics",
                image_url="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&h=500&fit=crop",
                quantity=15
            ),
            models.Product(
                name="Phone Charger",
                price=24.99,
                category="Electronics",
                image_url="https://images.unsplash.com/photo-1625948515291-69613efd103f?w=500&h=500&fit=crop",
                quantity=40
            ),
            models.Product(
                name="Sports Watch",
                price=199.99,
                category="Electronics",
                image_url="https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=500&h=500&fit=crop",
                quantity=10
            ),
            models.Product(
                name="Yoga Mat",
                price=34.99,
                category="Sports",
                image_url="https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=500&h=500&fit=crop",
                quantity=30
            ),
            models.Product(
                name="Dumbbell Set",
                price=49.99,
                category="Sports",
                image_url="https://images.unsplash.com/photo-1613803209306-c1754ca28e9d?w=500&h=500&fit=crop",
                quantity=20
            ),
            models.Product(
                name="Water Bottle",
                price=29.99,
                category="Sports",
                image_url="https://images.unsplash.com/photo-1602909932206-989191ae9317?w=500&h=500&fit=crop",
                quantity=60
            ),
        ]
        
        for product in products:
            db.add(product)
        db.commit()
        print(f"✓ Created {len(products)} sample products")
        
        print("\n✅ Database seeded successfully!")
        print("\nYou can now login with:")
        print("  Admin: admin@example.com / admin123")
        print("  User: user@example.com / user123")
        
    except Exception as e:
        print(f"❌ Error seeding data: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()
