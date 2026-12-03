from fastapi import FastAPI,Request,status
from .models import Base
from .database import engine
from .routers import auth,todos,admin,users
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

app=FastAPI()

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


app.mount("/static",StaticFiles(directory="TodoApp/static"),name="static")#jinja

@app.get("/")
def test(request:Request):
    return RedirectResponse(url="/todos/todo-page",status_code=status.HTTP_302_FOUND)


@app.get("/healthy")
def health_check():
    return{"status":"Healthy"}

app.include_router(auth.router)#authentication router to connect auth and main to run in swagger ui

app.include_router(admin.router)
app.include_router(todos.router)
app.include_router(users.router)


