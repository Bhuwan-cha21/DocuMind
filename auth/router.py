from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

from auth.service import login_user, register_user


router = APIRouter(prefix="/auth", tags=["Authentication"])
class AuthRequest(BaseModel):
    email: EmailStr
    password: str

@router.post("/register")
def register(request: AuthRequest):
    try:
        response = register_user(
            request.email,
            request.password
        )

        return {
            "message": "Registration successful",
            "user": response.user
        }

    except Exception as e:
        print(f"Registration error: {e}")

        raise HTTPException(
            status_code=400,
            detail="Registration failed"
        )


@router.post("/login")
def login(request: AuthRequest):
    try:
        response = login_user(
            request.email,
            request.password
        )

        return {
            "access_token": response.session.access_token,
            "refresh_token": response.session.refresh_token,
            "token_type": "bearer"
        }

    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )