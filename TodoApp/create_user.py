
from database import SessionLocal, engine, Base
from models import Users, Todos
from passlib.context import CryptContext

# Password hashing
bcrypt_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

# Create tables in PostgreSQL
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    username = input("Enter username: ")
    email = input("Enter email: ")
    password = input("Enter password: ")

    # Check existing username
    existing_user = db.query(Users).filter(
        Users.username == username
    ).first()

    if existing_user:
        print("Username already exists!")

    else:
        new_user = Users(
            email=email,
            username=username,
            first_name="Manoj",
            last_name="Kumar",
            hashed_password=bcrypt_context.hash(password),
            is_active=True,
            role="user"
        )

        db.add(new_user)
        db.commit()

        print("User created successfully!")

except Exception as e:
    db.rollback()
    print("Error:", e)

finally:
    db.close()

