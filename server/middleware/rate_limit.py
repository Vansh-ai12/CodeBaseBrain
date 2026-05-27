from fastapi import Request, HTTPException
import jwt

from database import SessionLocal
from models import User

from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"

MAX_ANALYSIS_LIMIT = 20


async def analysis_limit_middleware(
    request: Request,
    call_next
):

    path = request.url.path

    if (
        request.method == "POST"
        and "/analysis" in path
    ):

        auth_header = request.headers.get(
            "Authorization"
        )

        if not auth_header:

            raise HTTPException(
                status_code=401,
                detail="Authorization header missing"
            )

        token = auth_header.replace(
            "Bearer ",
            ""
        )

        try:

            payload = jwt.decode(
                token,
                SECRET_KEY,
                algorithms=[ALGORITHM]
            )

            user_id = payload.get("user_id")

            db = SessionLocal()

            user = db.query(User).filter(
                User.id == user_id
            ).first()

            if not user:

                raise HTTPException(
                    status_code=404,
                    detail="User not found"
                )

            if user.analysis_count >= MAX_ANALYSIS_LIMIT:

                raise HTTPException(
                    status_code=403,
                    detail="Analysis limit reached"
                )

        finally:

            db.close()

    response = await call_next(request)

    return response