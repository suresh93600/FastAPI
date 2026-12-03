from datetime import timedelta,datetime,timezone
from typing import Annotated
from ..database import SessionLocal
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException,Request, Form
from pydantic import BaseModel
from ..models import Users
from passlib.context import CryptContext
from starlette import status
from starlette.responses import RedirectResponse
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt, JWTError
from fastapi.templating import Jinja2Templates

router=APIRouter(
    prefix="/auth",
    tags=["auth"]
)
#start
SECRET_KEY='c8540a0635e88e5908a02708d02cd830cfa91f5d5c4f8416159e821508cf1c43'
ALGORITHM='HS256'
#end

bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')
oauth2_bearer=OAuth2PasswordBearer(tokenUrl="auth/token")

class CreateUserRequest(BaseModel):
    username:str
    email:str
    first_name:str
    last_name:str
    password:str
    role:str
    phone_number:str

class Token(BaseModel):
    access_token:str
    token_type:str

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close() 
db_dependency=Annotated[Session,Depends(get_db)]
templates=Jinja2Templates(directory="TodoApp/templates")


## page ##

@router.get("/login-page")
def render_login_page(request:Request):
    return templates.TemplateResponse(request=request, name="login.html")

@router.post("/login-page")
def login_page(request:Request, db:db_dependency,
               username:str=Form(...), password:str=Form(...)):
    user = authenticate_user(username, password, db)
    if not user:
        return templates.TemplateResponse(
            request=request, name="login.html",
            context={"msg": "Incorrect username or password"}
        )
    token = create_access_token(user.username, user.id, user.role, timedelta(minutes=60))
    response = RedirectResponse(url="/todos/todo-page", status_code=status.HTTP_302_FOUND)
    response.set_cookie(key="access_token", value=token, httponly=True)
    return response


@router.get("/register-page")
def render_register_page(request:Request):
    return templates.TemplateResponse(request=request, name="register.html")


## Endpoints ##
def authenticate_user(username:str,password:str,db):
    user=db.query(Users).filter(Users.username==username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password,user.hashed_password):
        return False
    return user

def create_access_token(username:str,user_id:int,role:str,expires_delts:timedelta):

    encode={"sub":username,"id":user_id,"role":role}
    expire=datetime.now(timezone.utc)+expires_delts
    encode.update({"exp":expire})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

def get_current_user(token:Annotated[str,Depends(oauth2_bearer)]):
    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username:str=payload.get("sub")
        user_id:int=payload.get("id")
        user_role:str=payload.get("role")
        if username is None or user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")
        return{"username":username,"id":user_id,"user_role":user_role}
    except jwt.JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")


@router.post("/",status_code=status.HTTP_201_CREATED)
def create_user(db:db_dependency,create_user_request:CreateUserRequest):
    create_user_model=Users(
        email=create_user_request.email,
        username=create_user_request.username,
        first_name=create_user_request.first_name,
        last_name=create_user_request.last_name,
        role=create_user_request.role,
        hashed_password=bcrypt_context.hash(create_user_request.password),
        is_active=True,
        phone_number=create_user_request.phone_number)#added phone_number field to the Users model   )
    db.add(create_user_model)
    db.commit()

@router.post("/token",response_model=Token)
def login_for_the_user(form_data:Annotated[OAuth2PasswordRequestForm,Depends()],db:db_dependency):
    user=authenticate_user(form_data.username,form_data.password,db)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Could not validate credentials")
    token=create_access_token(user.username,user.id,user.role,timedelta(minutes=20))
    
    return {"access_token":token,"token_type":"bearer"}
    