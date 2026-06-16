from werkzeug.security import generate_password_hash

from app import app
from extensions import db
from models import User


with app.app_context():

    db.create_all()

    admin = User.query.filter_by(
        email="admin@tma.com"
    ).first()

    if not admin:

        admin = User(
            name="Admin",
            email="admin@tma.com",
            password_hash=generate_password_hash(
                "admin123"
            ),
            role="admin"
        )

        db.session.add(admin)
        db.session.commit()

        print("Admin Created")

    else:
        print("Admin Already Exists")