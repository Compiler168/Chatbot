from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from database import get_db
from services.auth_service import signup_user, login_user, create_access_token

router = APIRouter(prefix="/api/auth", tags=["Auth"])


class SignupRequest(BaseModel):
    name: str
    email: str
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    token: str
    user: dict


@router.post("/signup", response_model=AuthResponse)
def signup(request: SignupRequest, db: Session = Depends(get_db)):
    """Register a new user with name, email, and password."""
    if not request.name.strip():
        raise HTTPException(status_code=400, detail="Name is required")
    if not request.email.strip():
        raise HTTPException(status_code=400, detail="Email is required")
    if len(request.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    try:
        user = signup_user(db, request.name.strip(), request.email.strip().lower(), request.password)
        access_token = create_access_token(data={"sub": user.id})

        return {
            "token": access_token,
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name,
                "picture": user.picture
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))


@router.post("/login", response_model=AuthResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate an existing user with email and password."""
    if not request.email.strip():
        raise HTTPException(status_code=400, detail="Email is required")
    if not request.password:
        raise HTTPException(status_code=400, detail="Password is required")

    try:
        user = login_user(db, request.email.strip().lower(), request.password)
        access_token = create_access_token(data={"sub": user.id})

        return {
            "token": access_token,
            "user": {
                "id": user.id,
                "email": user.email,
                "name": user.name,
                "picture": user.picture
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
