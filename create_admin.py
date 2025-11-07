"""
Script to create an admin user.
Run this script to create the first admin user.
"""
from app import create_app
from app.models import db, User, UserType, AccountStatus

app = create_app()

with app.app_context():
    email = input("Enter admin email: ")
    password = input("Enter admin password: ")
    name = input("Enter admin name: ")
    phone = input("Enter admin phone: ")
    
    # Check if admin already exists
    if User.query.filter_by(email=email).first():
        print("User with this email already exists!")
    else:
        admin = User(
            email=email,
            full_name=name,
            phone_number=phone,
            user_type=UserType.ADMIN,
            account_status=AccountStatus.ACTIVE,
            email_verified=True
        )
        admin.set_password(password)
        db.session.add(admin)
        db.session.commit()
        print(f"Admin user {email} created successfully!")

