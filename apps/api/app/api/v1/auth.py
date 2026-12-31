"""StaticFlowAI Authentication Routes v1"""

from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from app.auth.schemas import (
    UserRegister, UserRegisterResponse,
    UserLogin, UserLoginResponse,
    TokenRefresh, TokenRefreshResponse,
    PasswordChange, PasswordChangeResponse,
    UserProfile, SessionInfo, SecurityEventCreate
)
from app.auth.service import AuthenticationService, get_auth_service
from app.core.dependencies import get_db
from app.core.logging import get_logger
from app.core.exceptions import (
    StaticFlowAIError, NotFoundError, ValidationError
)
from apps.api.app.models import User, AuthenticationSession
from app.core.security import verify_password_hash, get_password_hash
from fastapi.security import OAuth2PasswordBearer

router = APIRouter(prefix="/auth", tags=["auth"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


@router.post("/register", response_model=UserRegisterResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: UserRegister,
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Register a new user account."""
    return service.register(payload)


@router.post("/login", response_model=UserLoginResponse)
async def login(
    request: Request,
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Authenticate user and issue access & refresh tokens."""
    # Read form data for email and password
    form_data = await request.form()
    email = form_data.get("email")
    password = form_data.get("password")
    
    if not email or not password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email and password are required"
        )
    
    login_data = UserLogin(email=email, password=password)
    return service.login(login_data.email, login_data.password)


@router.post("/refresh", response_model=TokenRefreshResponse)
async def refresh_token(
    refresh_token: str,
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Refresh access token using refresh token."""
    return service.refresh_access_token(refresh_token)


@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    refresh_token: str,
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Revoke a specific refresh token."""
    return service.logout(refresh_token)


@router.post("/logout-all", status_code=status.HTTP_200_OK)
async def logout_all(
    user_id: str,
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Revoke all refresh sessions for a user."""
    return service.logout_all(user_id)


@router.get("/me", response_model=UserProfile)
async def get_me(
    user_id: str,
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Get current user profile."""
    return service.get_me(user_id)


@router.post("/change-password", response_model=PasswordChangeResponse)
async def change_password(
    payload: PasswordChange,
    user_id: str,
    service: AuthenticationService = Depends(get_auth_service),
    db: Session = Depends(get_db),
):
    """Change user password."""
    return service.change_password(user_id, payload.old_password, payload.new_password)