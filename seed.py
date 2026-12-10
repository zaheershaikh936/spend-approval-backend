"""Seed demo users, categories, projects, and trips."""
from src.core.database import SessionLocal, Base, engine
import src.users.models  # noqa: F401
import src.requests.models  # noqa: F401
import src.templates.models  # noqa: F401
import src.recurring.models  # noqa: F401
from src.users.models import User
from src.requests.models import Category, Project, Trip
from src.core.security import hash_password

Base.metadata.create_all(bind=engine)

DEMO_USERS = [
    {"email": "employee@orvane.example", "name": "Alex Employee", "role": "employee"},
    {"email": "manager@orvane.example",  "name": "Sam Manager",   "role": "manager"},
    {"email": "nadia@orvane.example",    "name": "Nadia Approver","role": "nadia"},
    {"email": "finance@orvane.example",  "name": "Farah Finance",  "role": "finance"},
]

CATEGORIES = [
    {"name": "Software & Subscriptions", "requires_project": False, "requires_trip": False},
    {"name": "Hardware & Equipment",      "requires_project": True,  "requires_trip": False},
    {"name": "Travel & Accommodation",   "requires_project": False, "requires_trip": True},
    {"name": "Training & Conferences",   "requires_project": False, "requires_trip": False},
    {"name": "Office Supplies",          "requires_project": False, "requires_trip": False},
    {"name": "Marketing & Advertising",  "requires_project": True,  "requires_trip": False},
]

PROJECTS = ["Atlas Platform", "Mobile App Redesign", "Data Infrastructure", "Customer Portal"]
TRIPS = [
    {"name": "AWS re:Invent 2025", "destination": "Las Vegas, NV"},
    {"name": "GITEX 2025",         "destination": "Dubai, UAE"},
    {"name": "Sales Summit Q1",    "destination": "London, UK"},
]


def run() -> None:
    with SessionLocal() as db:
        for u in DEMO_USERS:
            if not db.query(User).filter(User.email == u["email"]).first():
                db.add(User(
                    email=u["email"],
                    name=u["name"],
                    role=u["role"],
                    password_hash=hash_password("password"),
                ))
                print(f"  + user {u['email']}")

        for c in CATEGORIES:
            if not db.query(Category).filter(Category.name == c["name"]).first():
                db.add(Category(**c))
                print(f"  + category {c['name']}")

        for name in PROJECTS:
            if not db.query(Project).filter(Project.name == name).first():
                db.add(Project(name=name))
                print(f"  + project {name}")

        for t in TRIPS:
            if not db.query(Trip).filter(Trip.name == t["name"]).first():
                db.add(Trip(**t))
                print(f"  + trip {t['name']}")

        db.commit()
    print("Seed complete.")


if __name__ == "__main__":
    run()
