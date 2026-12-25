from sqlalchemy.orm import Session

from .models import Todos, Users
from .schemas import CreateUserRequest, TodoRequest
from .security import hash_password, verify_password


def authenticate_user(username: str, password: str, db: Session):
    user = db.query(Users).filter(Users.username == username).first()
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def create_user(db: Session, create_user_request: CreateUserRequest) -> Users:
    user_model = Users(
        email=create_user_request.email,
        username=create_user_request.username,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        role=create_user_request.role,
        hashed_password=hash_password(create_user_request.password),
        is_active=True,
        phone_number=create_user_request.phone_number,
    )
    db.add(user_model)
    db.commit()
    return user_model


def get_todos_by_owner(db: Session, owner_id: int):
    return db.query(Todos).filter(Todos.owner_id == owner_id).all()


def get_todo_by_id(db: Session, todo_id: int, owner_id: int | None = None):
    query = db.query(Todos).filter(Todos.id == todo_id)
    if owner_id is not None:
        query = query.filter(Todos.owner_id == owner_id)
    return query.first()


def create_todo(db: Session, todo_request: TodoRequest, owner_id: int) -> Todos:
    todo_model = Todos(**todo_request.model_dump(), owner_id=owner_id)
    db.add(todo_model)
    db.commit()
    return todo_model


def update_todo(db: Session, todo_model: Todos, todo_request: TodoRequest) -> Todos:
    todo_model.title = todo_request.title
    todo_model.description = todo_request.description
    todo_model.priority = todo_request.priority
    todo_model.complete = todo_request.complete
    db.add(todo_model)
    db.commit()
    return todo_model


def delete_todo(db: Session, todo_id: int, owner_id: int | None = None) -> None:
    query = db.query(Todos).filter(Todos.id == todo_id)
    if owner_id is not None:
        query = query.filter(Todos.owner_id == owner_id)
    query.delete()
    db.commit()


def get_all_todos(db: Session):
    return db.query(Todos).all()


def get_user_by_id(db: Session, user_id: int):
    return db.query(Users).filter(Users.id == user_id).first()


def update_user_password(db: Session, user_model: Users, new_password: str) -> None:
    user_model.hashed_password = hash_password(new_password)
    db.add(user_model)
    db.commit()


def update_user_phone(db: Session, user_model: Users, phone_number: str) -> None:
    user_model.phone_number = phone_number
    db.add(user_model)
    db.commit()
