"""
EcoTrace Demonstration Seeder
Populates initial demo accounts: Admin, Resident, Worker, Recycler.
"""
import os

from app import create_app
from app.extensions import db
from app.models.user import User

def seed_demo_users():
    demo_password = os.getenv("DEMO_USER_PASSWORD")
    if not demo_password:
        raise RuntimeError("DEMO_USER_PASSWORD must be set before seeding demo users")

    app = create_app()
    with app.app_context():
        db.create_all()

        demo_users = [
            {
                "full_name": "Municipal Admin Officer",
                "email": "admin@ecotrace.org",
                "phone": "+91 9820011223",
                "role": "admin",
                "password": demo_password
            },
            {
                "full_name": "Rahul Sharma",
                "email": "rahul.resident@gmail.com",
                "phone": "+91 9819922334",
                "role": "resident",
                "password": demo_password
            },
            {
                "full_name": "Sunil Jadhav",
                "email": "sunil.worker@ecotrace.org",
                "phone": "+91 9876543210",
                "role": "worker",
                "password": demo_password
            },
            {
                "full_name": "GreenEarth Recycling Hub",
                "email": "greenearth.recycle@ecotrace.org",
                "phone": "+91 9765432109",
                "role": "recycler",
                "password": demo_password
            }
        ]

        count = 0
        for u in demo_users:
            existing = User.query.filter_by(email=u["email"]).first()
            if not existing:
                user = User(
                    full_name=u["full_name"],
                    email=u["email"],
                    phone=u["phone"],
                    role=u["role"]
                )
                user.set_password(u["password"])
                db.session.add(user)
                count += 1

        db.session.commit()
        print(f"[SUCCESS] Seeded {count} new demo user accounts.")

if __name__ == '__main__':
    seed_demo_users()

