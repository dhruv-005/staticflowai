"""StaticFlowAI Authentication Service"""
from fastapi.security import OAuth2PasswordBearer

import uuid
import hashlib
import time
from datetime import datetime, timedelta, timezone
from typing import Optional, Tuple

from fastapi import Depends, HTTPException, status
from jose import JWTError, jwt as jjwt
from argon2 import PasswordHasher
from sqlalchemy.orm import Session

from app.auth.schemas import (
    UserRegister, UserRegisterResponse,
    UserLogin, UserLoginResponse,
    TokenRefresh, TokenRefreshResponse,
    PasswordChange, PasswordChangeResponse,
    UserProfile, SessionInfo, SecurityEventCreate
)
from app.database import get_db, SessionLocal
from apps.api.app.models import User, AuthenticationSession
from app.core.configuration import settings
from app.core.logging import get_logger
from app.core.exceptions import StaticFlowAIError, NotFoundError, ValidationError

logger = get_logger(__name__)
password_hasher = PasswordHasher()

# OAuth2 password bearer for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


# ─── JWT Token Generation ──────────────────────────────────────────────

def _create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> str:
    """Create a JWT access token."""
    now = datetime.now(timezone.utc)
    expire = now + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode = {"exp": expire, "iat": now, "sub": subject, "type": "access"}
    encoded = jjwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)
    return encoded


def _create_refresh_token() -> str:
    """Create a cryptographically secure refresh token."""
    return uuid.uuid4().hex


def _hash_refresh_token(token: str) -> str:
    """Hash a refresh token for secure storage."""
    return hashlib.sha256(token.encode()).hexdigest()


# ─── Authentication Service ────────────────────────────────────────────

class AuthenticationService:
    """Core authentication business logic."""

    def __init__(self, db_session=None):
        self.db = db_session or SessionLocal()
        self._committed = False

    def __del__(self):
        if self.db:
            try:
                if not self._committed:
                    self.db.rollback()
                self.db.close()
            except Exception:
                pass

    def _commit(self):
        self._committed = True
        try:
            self.db.commit()
        except Exception:
            self.db.rollback()
            self._committed = False

    def register(self, payload: UserRegister) -> UserRegisterResponse:
        """Register a new user."""
        # Normalize email
        email = payload.email.lower().strip()

        # Check for existing user
        existing = self.db.query(User).filter(User.email == email).first()
        if existing:
            raise ValidationError(
                code="DUPLICATE_EMAIL",
                message="Email address already registered",
                status_code=status.HTTP_409_CONFLICT
            )

        # Hash password
        password_hash = password_hasher.hash(payload.password)

        # Create user with safe defaults
        user = User(
            email=email,
            full_name=payload.full_name,
            password_hash=password_hash,
            is_active=True,
            is_superuser=False,
            is_verified=False,
        )

        self.db.add(user)
        self._commit()

        # Create access token
        access_token = _create_access_token(
            subject=f"{user.id}",
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )

        # Create refresh token
        refresh_token = _create_refresh_token()
        refresh_token_hash = _hash_refresh_token(refresh_token)

        # Persist refresh session
        auth_session = AuthenticationSession(
            user_id=user.id,
            token_family=refresh_token_hash,
            refresh_token_hash=refresh_token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days),
        )
        self.db.add(auth_session)
        self._commit()

        # Build user profile
        user_profile = UserProfile(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            is_verified=user.is_verified,
            last_login_at=user.last_login_at,
            created_at=user.created_at,
        )

        return UserRegisterResponse(
            user_id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            iat=datetime.now(timezone.utc),
        )

    def login(self, email: str, password: str) -> UserLoginResponse:
        """Authenticate user and issue tokens."""
        # Normalize email
        email = email.lower().strip()

        # Find user
        user = self.db.query(User).filter(User.email == email).first()
        if not user:
            # Generic failure message to prevent user enumeration
            raise StaticFlowAIError(
                code="AUTHENTICATION_FAILED",
                message="Incorrect email or password",
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        # Check account status
        if not user.is_active:
            raise StaticFlowAIError(
                code="ACCOUNT_DISABLED",
                message="Account is disabled",
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        # Verify password
        try:
            password_hasher.verify(user.password_hash, password)
        except Exception:
            raise StaticFlowAIError(
                code="AUTHENTICATION_FAILED",
                message="Incorrect email or password",
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        # Update last login
        user.last_login_at = datetime.now(timezone.utc)
        self._commit()

        # Create access token
        access_token = _create_access_token(
            subject=f"{user.id}",
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )

        # Create refresh token
        refresh_token = _create_refresh_token()
        refresh_token_hash = _hash_refresh_token(refresh_token)

        # Revoke previous refresh sessions for this user
        self.db.query(AuthenticationSession).filter(
            AuthenticationSession.user_id == user.id
        ).delete()
        self._commit()

        # Persist new refresh session
        auth_session = AuthenticationSession(
            user_id=user.id,
            token_family=refresh_token_hash,
            refresh_token_hash=refresh_token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days),
        )
        self.db.add(auth_session)
        self._commit()

        # Build user profile
        user_profile = UserProfile(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            is_verified=user.is_verified,
            last_login_at=user.last_login_at,
            created_at=user.created_at,
        )

        return UserLoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            expires_in=settings.access_token_expire_minutes * 60,
            user=user_profile.dict(),
        )

    def refresh_access_token(self, refresh_token: str) -> TokenRefreshResponse:
        """Refresh access token using refresh token."""
        # Hash the provided refresh token
        refresh_token_hash = _hash_refresh_token(refresh_token)

        # Find valid session
        auth_session = self.db.query(AuthenticationSession).filter(
            AuthenticationSession.refresh_token_hash == refresh_token_hash,
            AuthenticationSession.revoked_at.is_(None),
            AuthenticationSession.expires_at > datetime.now(timezone.utc)
        ).first()

        if not auth_session:
            raise StaticFlowAIError(
                code="TOKEN_INVALID",
                message="Invalid or expired refresh token",
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        # Get user
        user = self.db.query(User).filter(User.id == auth_session.user_id).first()
        if not user or not user.is_active:
            raise StaticFlowAIError(
                code="SESSION_EXPIRED",
                message="Session expired or user inactive",
                status_code=status.HTTP_401_UNAUTHORIZED
            )

        # Revoke old refresh token
        auth_session.revoked_at = datetime.now(timezone.utc)
        self._commit()

        # Create new refresh token
        new_refresh_token = _create_refresh_token()
        new_refresh_token_hash = _hash_refresh_token(new_refresh_token)

        # Create new auth session
        new_session = AuthenticationSession(
            user_id=user.id,
            token_family=auth_session.token_family,
            refresh_token_hash=new_refresh_token_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_expire_days),
        )
        self.db.add(new_session)
        self._commit()

        # Create new access token
        access_token = _create_access_token(
            subject=f"{user.id}",
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
        )

        # Build user profile
        user = self.db.query(User).filter(User.id == auth_session.user_id).first()
        user_profile = UserProfile(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            is_verified=user.is_verified,
            last_login_at=user.last_login_at,
            created_at=user.created_at,
        )

        return TokenRefreshResponse(
            access_token=access_token,
            refresh_token=new_refresh_token,
            token_type="bearer",
            expires_in=settings.access_token_expire_minutes * 60,
        )

    def logout(self, refresh_token: str) -> dict:
        """Revoke a specific refresh token."""
        refresh_token_hash = _hash_refresh_token(refresh_token)

        auth_session = self.db.query(AuthenticationSession).filter(
            AuthenticationSession.refresh_token_hash == refresh_token_hash
        ).first()

        if auth_session:
            auth_session.revoked_at = datetime.now(timezone.utc)
            self._commit()

        return {"detail": "Session revoked"}

    def logout_all(self, user_id: str) -> dict:
        """Revoke all refresh sessions for a user."""
        self.db.query(AuthenticationSession).filter(
            AuthenticationSession.user_id == user_id
        ).delete()
        self._commit()

        return {"detail": "All sessions revoked"}

    def get_me(self, user_id: str) -> UserProfile:
        """Get current user profile."""
        user = self.db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        if not user:
            raise NotFoundError(code="USER_NOT_FOUND", message="User not found")

        return UserProfile(
            id=str(user.id),
            email=user.email,
            full_name=user.full_name,
            is_active=user.is_active,
            is_verified=user.is_verified,
            last_login_at=user.last_login_at,
            created_at=user.created_at,
        )

    def change_password(self, user_id: str, old_password: str, new_password: str) -> dict:
        """Change user password."""
        user = self.db.query(User).filter(User.id == uuid.UUID(user_id)).first()
        if not user:
            raise NotFoundError(code="USER_NOT_FOUND", message="User not found")

        # Verify old password
        try:
            password_hasher.verify(user.password_hash, old_password)
        except Exception:
            raise ValidationError(
                code="INVALID_PASSWORD",
                message="Current password is incorrect",
                status_code=status.HTTP_400_BAD_REQUEST
            )

        # Hash new password
        new_password_hash = password_hasher.hash(new_password)
        user.password_hash = new_password_hash
        self._commit()

        return {"detail": "Password changed successfully"}


# Dependency to get authentication service
def get_auth_service(db: Session = Depends(get_db)) -> AuthenticationService:
    """Dependency to get authentication service with DB session."""
    return AuthenticationService(db)