# TodoApp

A FastAPI full-stack Todo application with MySQL, SQLAlchemy, Alembic, JWT authentication, and Jinja2 templates.

## Project Structure

```
TodoApp/
├── app/
│   ├── routers/
│   │   ├── admin.py
│   │   ├── auth.py
│   │   ├── todos.py
│   │   └── users.py
│   ├── templates/
│   ├── static/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── crud.py
│   └── security.py
├── alembic/
├── tests/
│   ├── __init__.py
│   ├── utils.py
│   ├── test_main.py
│   ├── test_auth.py
│   ├── test_todos.py
│   ├── test_admin.py
│   ├── test_users.py
│   └── test_example.py
├── alembic.ini
├── requirements.txt
├── pytest.ini
├── .env
├── .env.example
├── .gitignore
└── README.md
```

## Setup & Run

1. Copy `.env.example` to `.env` and update your database URL and secret key.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the development server from inside `TodoApp/`:
   ```bash
   uvicorn app.main:app --reload
   ```
4. Run tests from inside `TodoApp/`:
   ```bash
   pytest -v
   ```
