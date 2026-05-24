from fastapi import FastAPI

from database import engine, Base

from routes import user,project

import models

app = FastAPI()

Base.metadata.create_all(bind=engine)

app.include_router(user.router)

app.include_router(project.router)




@app.get("/")
def read_root():
    return {"message": "Server Running"}


