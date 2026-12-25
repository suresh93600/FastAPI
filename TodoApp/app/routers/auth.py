from datetime import timedelta
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from starlette import status
from starlette.responses import RedirectResponse

from .. import crud
from ..database import get_db
from ..schemas import CreateUserRequest, Token
from ..security import (
    ALGORITHM,
    SECRET_KEY,
    bcrypt_context,
    create_access_token,
    get_current_user,
)

router = APIRouter(prefix="/auth", tags=["auth"])

db_dependency = Annotated[Session, Depends(get_db)]
templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parent.parent / "templates")
)
authenticate_user = crud.authenticate_user


## Pages ##


@router.get("/login-page")
def render_login_page(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")


@router.post("/login-page")
def login_page(
    request: Request,
    db: db_dependency,
    username: str = Form(...),
    password: str = Form(...),
):
    user = authenticate_user(username, password, db)
    if not user:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"msg": "Incorrect username or password"},
        )
    token = create_access_token(
        user.username, user.id, user.role, timedelta(minutes=60)
    )
    response = RedirectResponse(
        url="/todos/todo-page", status_code=status.HTTP_302_FOUND
    )
    response.set_cookie(key="access_token", value=token, httponly=True)
    return response


@router.get("/register-page")
def render_register_page(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")


## Endpoints ##


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_user(db: db_dependency, create_user_request: CreateUserRequest):
    try:
        crud.create_user(db, create_user_request)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already exists",
        )


@router.post("/token", response_model=Token)
def login_for_the_user(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: db_dependency,
):
    user = authenticate_user(form_data.username, form_data.password, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
    token = create_access_token(
        user.username, user.id, user.role, timedelta(minutes=20)
    )
    return {"access_token": token, "token_type": "bearer"}
