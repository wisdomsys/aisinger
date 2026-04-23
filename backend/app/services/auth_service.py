"""Authentication service for AICoverHub.

Handles user registration, login, token management, and password operations.
"""

from __future__ import annotations

import logging
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import (
    TokenResponse,
    UserLoginRequest,
    UserRegisterRequest,
)
from app.utils.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_password,
    verify_password,
)

logger = logging.getLogger(__name__)


class AuthService:
    """Service class for authentication operations.

    Provides methods for user registration, login, token refresh,
    and password management.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize the auth service.

        Args:
            session: The async database session.
        """
        self.session = session

    async def register(self, data: UserRegisterRequest) -> User:
        """Register a new user account.

        Validates that the username and email are not already taken,
        hashes the password, and creates a new User record.

        Args:
            data: Registration request data containing username, email, and password.

        Returns:
            User: The newly created user ORM instance.

        Raises:
            HTTPException: 409 if the username or email is already registered.
        """
        # Check for existing username
        existing_user = await self.session.execute(
            select(User).where(User.username == data.username)
        )
        if existing_user.scalar_one_or_none() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Username '{data.username}' is already taken.",
            )

        # Check for existing email
        existing_email = await self.session.execute(
            select(User).where(User.email == data.email)
        )
        if existing_email.scalar_one_or_none() is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email address is already registered.",
            )

        # Create user
        user = User(
            username=data.username,
            email=data.email,
            hashed_password=hash_password(data.password),
        )
        self.session.add(user)
        await self.session.flush()

        logger.info(f"New user registered: {user.username} (id={user.id})")
        return user

    async def login(self, data: UserLoginRequest) -> TokenResponse:
        """Authenticate a user and issue JWT tokens.

        Accepts either a username or email in the username field.
        Verifies the password and returns access and refresh tokens.

        Args:
            data: Login request containing username/email and password.

        Returns:
            TokenResponse: JWT access and refresh tokens.

        Raises:
            HTTPException: 401 if the credentials are invalid.
        """
        # Find user by username or email
        query = select(User).where(
            (User.username == data.username) | (User.email == data.username)
        )
        result = await self.session.execute(query)
        user = result.scalar_one_or_none()

        if user is None or not verify_password(data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password.",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Generate tokens
        token_data = {"sub": str(user.id), "username": user.username}
        access_token = create_access_token(token_data)
        refresh_token = create_refresh_token(token_data)

        logger.info(f"User logged in: {user.username} (id={user.id})")
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )

    async def refresh_token(self, refresh_token_str: str) -> TokenResponse:
        """Exchange a refresh token for new access and refresh tokens.

        Args:
            refresh_token_str: The refresh token string.

        Returns:
            TokenResponse: New JWT access and refresh tokens.

        Raises:
            HTTPException: 401 if the refresh token is invalid or the user
                does not exist.
        """
        payload = decode_refresh_token(refresh_token_str)
        user_id: str | None = payload.get("sub")

        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token.",
            )

        result = await self.session.execute(
            select(User).where(User.id == int(user_id))
        )
        user = result.scalar_one_or_none()

        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found.",
            )

        token_data = {"sub": str(user.id), "username": user.username}
        new_access_token = create_access_token(token_data)
        new_refresh_token = create_refresh_token(token_data)

        return TokenResponse(
            access_token=new_access_token,
            refresh_token=new_refresh_token,
        )

    async def change_password(
        self,
        user: User,
        current_password: str,
        new_password: str,
    ) -> None:
        """Change a user's password.

        Args:
            user: The authenticated user.
            current_password: The user's current password for verification.
            new_password: The desired new password.

        Raises:
            HTTPException: 400 if the current password is incorrect.
        """
        if not verify_password(current_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Current password is incorrect.",
            )

        user.hashed_password = hash_password(new_password)
        self.session.add(user)
        await self.session.flush()

        logger.info(f"Password changed for user: {user.username} (id={user.id})")
