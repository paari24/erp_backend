"""
Script to create the first SuperAdmin user.
Run this after setting up the database and running migrations.

Usage:
    python create_superadmin.py
"""

from app.database import SessionLocal
from app.models.user import User
from app.models.role import Role
from app.utils.security import hash_password

def create_superadmin():
    """Create the first SuperAdmin user"""
    db = SessionLocal()

    try:
        # Check if SuperAdmin already exists
        existing_superadmin = db.query(User).filter(User.email == "superadmin@erp.com").first()

        if existing_superadmin:
            print("❌ SuperAdmin already exists!")
            print(f"   Email: {existing_superadmin.email}")
            return

        # Get SuperAdmin role
        superadmin_role = db.query(Role).filter(Role.name == "SuperAdmin").first()

        if not superadmin_role:
            print("❌ SuperAdmin role not found in database!")
            print("   Please run migrations first: alembic upgrade head")
            return

        # Create SuperAdmin user
        superadmin = User(
            email="superadmin@erp.com",
            password_hash=hash_password("SuperAdmin123"),
            full_name="Super Administrator",
            phone=None,
            is_active=True,
            is_verified=True,
            institution_id=None  # SuperAdmin doesn't belong to any institution
        )

        # Assign SuperAdmin role
        superadmin.roles = [superadmin_role]

        db.add(superadmin)
        db.commit()

        print("✅ SuperAdmin created successfully!")
        print("\n" + "="*50)
        print("📧 Email:    superadmin@erp.com")
        print("🔑 Password: SuperAdmin123")
        print("="*50)
        print("\n⚠️  IMPORTANT: Change this password immediately after first login!")
        print("\n🚀 You can now start the server and login:")
        print("   uvicorn app.main:app --reload")

    except Exception as e:
        print(f"❌ Error creating SuperAdmin: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_superadmin()
