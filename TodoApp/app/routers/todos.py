from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path as ApiPath, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from starlette import status
from starlette.responses import RedirectResponse

from .. import crud
from ..database import get_db
from ..schemas import TodoRequest
from ..security import get_current_user

templates = Jinja2Templates(
    directory=str(Path(__file__).resolve().parent.parent / "templates")
)

router = APIRouter(prefix="/todos", tags=["todos"])

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]


def redirect_to_login():
    redirect_response = RedirectResponse(
        url="/auth/login-page", status_code=status.HTTP_302_FOUND
    )
    redirect_response.delete_cookie(key="access_token")
    return redirect_response


## Pages ##


@router.get("/todo-page")
async def render_todo_page(request: Request, db: db_dependency):
    try:
        user = get_current_user(request.cookies.get("access_token"))
        if user is None:
            return redirect_to_login()

        todos = crud.get_todos_by_owner(db, user.get("id"))
        return templates.TemplateResponse(
            request=request,
            name="todo.html",
            context={"todos": todos, "user": user},
        )
    except Exception:
        return redirect_to_login()


@router.get("/add-todo-page")
async def render_add_todo_page(request: Request):
    try:
        user = get_current_user(request.cookies.get("access_token"))
        if user is None:
            return redirect_to_login()

        return templates.TemplateResponse(
            request=request, name="add-todo.html", context={"user": user}
        )
    except Exception:
        return redirect_to_login()


@router.get("/edit-todo-page/{todo_id}")
async def render_edit_todo_page(
    request: Request, todo_id: int, db: db_dependency
):
    try:
        user = get_current_user(request.cookies.get("access_token"))
        if user is None:
            return redirect_to_login()

        todo = crud.get_todo_by_id(db, todo_id)
        return templates.TemplateResponse(
            request=request,
            name="edit-todo.html",
            context={"todo": todo, "user": user},
        )
    except Exception:
        return redirect_to_login()


## Endpoints ##


@router.get("/", status_code=status.HTTP_200_OK)
def read_all(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    return crud.get_todos_by_owner(db, user.get("id"))


@router.get("/todo/{todo_id}", status_code=status.HTTP_200_OK)
def read_todo(
    user: user_dependency, db: db_dependency, todo_id: int = ApiPath(gt=0)
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    todo_model = crud.get_todo_by_id(db, todo_id, owner_id=user.get("id"))
    if todo_model is not None:
        return todo_model
    raise HTTPException(status_code=404, detail="Todo not found.")


@router.post("/todo", status_code=status.HTTP_201_CREATED)
def create_todo(
    user: user_dependency, db: db_dependency, todo_request: TodoRequest
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")
    crud.create_todo(db, todo_request, owner_id=user.get("id"))


@router.put("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def update_todo(
    user: user_dependency,
    db: db_dependency,
    todo_request: TodoRequest,
    todo_id: int = ApiPath(gt=0),
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    todo_model = crud.get_todo_by_id(db, todo_id, owner_id=user.get("id"))
    if todo_model is None:
        raise HTTPException(status_code=404, detail="Todo not found.")

    crud.update_todo(db, todo_model, todo_request)


@router.delete("/todo/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo(
    user: user_dependency, db: db_dependency, todo_id: int = ApiPath(gt=0)
):
    if user is None:
        raise HTTPException(status_code=401, detail="Authentication Failed")

    todo_model = crud.get_todo_by_id(db, todo_id, owner_id=user.get("id"))
    if todo_model is None:
        raise HTTPException(status_code=404, detail="Todo not found.")

    crud.delete_todo(db, todo_id, owner_id=user.get("id"))
