from fastapi import FastAPI , Request
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base

from routes import user,project

import models

from middleware.rate_limit import (
    analysis_limit_middleware
)

from sqlalchemy import inspect, text

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

def _dev_ensure_users_schema():
    """
    SQLAlchemy's create_all() does NOT migrate existing tables.
    If the DB was created with older column names, rename them to match current models.
    """
    try:
        inspector = inspect(engine)
        if "users" not in inspector.get_table_names():
            return

        cols = {c["name"] for c in inspector.get_columns("users")}

        renames = []
        if "username" not in cols and "name" in cols:
            renames.append(("name", "username"))
        if "email" not in cols and "emailId" in cols:
            renames.append(("emailId", "email"))
        if "hashed_password" not in cols and "passWd" in cols:
            renames.append(("passWd", "hashed_password"))

        if not renames:
            return

        with engine.begin() as conn:
            for old, new in renames:
                conn.execute(text(f'ALTER TABLE users RENAME COLUMN "{old}" TO {new};'))
    except Exception:
        return

_dev_ensure_users_schema()



app.middleware("http")(
    analysis_limit_middleware
)

app.include_router(user.router)


app.include_router(project.router)




@app.get("/")
def read_root():
    return {"message": "Server Running"}


