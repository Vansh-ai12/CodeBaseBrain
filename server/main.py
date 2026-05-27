from fastapi import FastAPI , Request

from database import engine, Base

from routes import user,project

import models

from middleware.rate_limit import (
    analysis_limit_middleware
)

app = FastAPI()

Base.metadata.create_all(bind=engine)



app.middleware("http")(
    analysis_limit_middleware
)

app.include_router(user.router)


app.include_router(project.router)




@app.get("/")
def read_root():
    return {"message": "Server Running"}


