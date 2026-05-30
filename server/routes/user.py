from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from auth.auth_handler import create_access_token
from database import get_db
from schemas import UserSchema, UserLoginSchema
from models import User

from passlib.context import CryptContext

pwd_context = CryptContext(
    # bcrypt has platform/version quirks on Windows/Python 3.13 and also has a 72-byte password limit.
    # pbkdf2_sha256 is stable across platforms and avoids that limit.
    schemes=["pbkdf2_sha256"],
    deprecated="auto"
)

router = APIRouter(
    prefix="/user",
    tags=["User"]
)

@router.post("/signup")
def signup(user: UserSchema, db: Session = Depends(get_db)):

    try:
        if len(user.password.encode("utf-8")) > 4096:
            raise HTTPException(status_code=400, detail="Password too long")

        existing_user = db.query(User).filter(User.email == user.email).first()

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

        hashed_password = pwd_context.hash(user.password)

        new_user = User(username=user.username, email=user.email, hashed_password=hashed_password)

        db.add(new_user)

        db.commit()

        db.refresh(new_user)

        token = create_access_token(
            {
                "user_id": str(new_user.id),
                "email": new_user.email,
            }
        )

        return {
            "message": "User signed up successfully",
            "user_id": str(new_user.id),
            "access_token": token,
            "token_type": "bearer",
        }

    except SQLAlchemyError as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )


@router.post("/login")
def login(
    data: UserLoginSchema,
    db: Session = Depends(get_db)
):

    try:
        if len(data.password.encode("utf-8")) > 4096:
            raise HTTPException(status_code=400, detail="Password too long")

        existing_user = db.query(User).filter(User.email == data.email).first()

        if not existing_user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        is_valid_password = pwd_context.verify(data.password, existing_user.hashed_password)

        if not is_valid_password:
            raise HTTPException(
                status_code=401,
                detail="Invalid password"
            )

        token = create_access_token(
            {
                "user_id": str(existing_user.id),
                "email": existing_user.email,
            }
        )

        return {
            "access_token": token,
            "token_type": "bearer"
        }

    except HTTPException as e:
        raise e

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )