from fastapi import Request
import jwt
from jwt.exceptions import InvalidTokenError
from starlette.responses import JSONResponse

from database import SessionLocal
from models import User

import uuid
from config import get_secret_key

SECRET_KEY = get_secret_key()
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
            return JSONResponse(
                status_code=401,
                content={"detail": "Authorization header missing"},
            )

        token = auth_header.replace(
            "Bearer ",
            ""
        )

        db = None
        try:

            try:
                payload = jwt.decode(
                    token,
                    SECRET_KEY,
                    algorithms=[ALGORITHM]
                )
            except InvalidTokenError:
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Invalid or expired token"},
                )

            user_id = payload.get("user_id")

            if not user_id:
                return JSONResponse(
                    status_code=401,
                    content={"detail": "Invalid token payload"},
                )

            db = SessionLocal()

            user = db.query(User).filter(
                User.id == uuid.UUID(user_id)
            ).first()

            if not user:

                return JSONResponse(
                    status_code=404,
                    content={"detail": "User not found"},
                )

            if user.analysis_count >= MAX_ANALYSIS_LIMIT:

                return JSONResponse(
                    status_code=403,
                    content={"detail": "Analysis limit reached"},
                )

        finally:

            if db is not None:
                db.close()

    response = await call_next(request)

    return response