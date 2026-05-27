import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from auth.auth_handler import create_access_token
from database import get_db
from schemas import UserSchema
from models import User

from passlib.context import CryptContext

import jwt

from dotenv import load_dotenv
import os

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")

ALGORITHM = "HS256"

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

router = APIRouter(
    prefix="/user",
    tags=["User"]
)

@router.post("/signup")
def signup(user: UserSchema, db: Session = Depends(get_db)):

    try:

        existing_user = db.query(User).filter(
            User.emailId == user.emailId
        ).first()

        if existing_user:
            raise HTTPException(
                status_code=400,
                detail="Email already registered"
            )

        hashed_password = pwd_context.hash(user.password)

        new_user = User(
            username=user.username,
            emailId=user.emailId,
            hashed_password=hashed_password
        )

        db.add(new_user)

        db.commit()

        db.refresh(new_user)

        return {
            "message": "User signed up successfully",
            "user_id": new_user.id
        }

    except SQLAlchemyError as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Database error: {str(e)}"
        )


@router.post("/login")
def login(
    email: str,
    password: str,
    db: Session = Depends(get_db)
):

    try:

        existing_user = db.query(User).filter(
            User.emailId == email
        ).first()

        if not existing_user:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        is_valid_password = pwd_context.verify(
            password,
            existing_user.hashed_password
        )

        if not is_valid_password:
            raise HTTPException(
                status_code=401,
                detail="Invalid password"
            )

        payload = {
            "user_id": existing_user.id,
            "email": existing_user.emailId,
            "exp": datetime.utcnow() + datetime.timedelta(hours=1)
        }

        token = create_access_token({
            "user_id":existing_user.id,
            "email":existing_user.emailId
        })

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