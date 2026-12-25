from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette import status

from .. import crud
from ..database import get_db
from ..schemas import UserVerificationRequest
from ..security import get_current_user, verify_password

router = APIRouter(prefix="/users", tags=["users"])

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


@router.get("/", status_code=status.HTTP_200_OK)
def get_user(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    return crud.get_user_by_id(db, user.get("id"))


@router.put("/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(
    user: user_dependency,
    db: db_dependency,
    user_verification_request: UserVerificationRequest,
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    user_model = crud.get_user_by_id(db, user.get("id"))

    if not verify_password(
        user_verification_request.password, user_model.hashed_password
    ):
        raise HTTPException(status_code=401, detail="Error on password change")
    crud.update_user_password(
        db, user_model, user_verification_request.new_password
    )


@router.put("/phonenumber/{phone_number}", status_code=status.HTTP_204_NO_CONTENT)
def change_phone_number(
    user: user_dependency, db: db_dependency, phone_number: str
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    user_model = crud.get_user_by_id(db, user.get("id"))
    crud.update_user_phone(db, user_model, phone_number)
