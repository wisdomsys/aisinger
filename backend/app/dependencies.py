"""Dependency injection helpers for AICoverHub.

Provides reusable FastAPI dependencies for database sessions,
current user resolution, and service instantiation.
"""

from __future__ import annotations

from typing import Annotated, AsyncGenerator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_async_session
from app.models.user import User
from app.utils.security import decode_access_token

security_scheme = HTTPBearer()


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security_scheme)],
    session: Annotated[AsyncSession, Depends(get_async_session)],
) -> User:
    """Resolve the current authenticated user from the JWT token.

    Args:
        credentials: The HTTP Bearer token credentials.
        session: The async database session.

    Returns:
        User: The authenticated user ORM instance.

    Raises:
        HTTPException: 401 if the token is invalid, expired, or the user
            does not exist.
    """
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        user_id: str | None = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    result = await session.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()

    if user is None:
        raise credentials_exception

    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Alias for the async session dependency.

    Yields:
        AsyncSession: An async SQLAlchemy session.
    """
    async for session in get_async_session():
        yield session


DBSession = Annotated[AsyncSession, Depends(get_db_session)]
