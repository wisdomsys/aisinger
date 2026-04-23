"""Pydantic schemas for user-related request/response models."""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


# --- Request Schemas ---

class UserRegisterRequest(BaseModel):
    """Schema for user registration request body.

    Attributes:
        username: Desired username, 3-64 characters.
        email: Valid email address.
        password: Password, minimum 8 characters.
    """

    username: str = Field(
        ..., min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$",
        description="Username (3-64 chars, alphanumeric, underscore, hyphen).",
    )
    email: EmailStr = Field(..., description="Valid email address.")
    password: str = Field(
        ..., min_length=8, max_length=128,
        description="Password (minimum 8 characters).",
    )


class UserLoginRequest(BaseModel):
    """Schema for user login request body.

    Attributes:
        username: Username or email address.
        password: User password.
    """

    username: str = Field(..., description="Username or email.")
    password: str = Field(..., description="Password.")


class UserUpdateRequest(BaseModel):
    """Schema for updating user profile.

    All fields are optional; only provided fields will be updated.

    Attributes:
        username: New display name.
        email: New email address.
        avatar_url: New avatar image URL.
    """

    username: str | None = Field(
        None, min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$",
    )
    email: EmailStr | None = None
    avatar_url: str | None = Field(None, max_length=512)


class ChangePasswordRequest(BaseModel):
    """Schema for changing user password.

    Attributes:
        current_password: The user's current password.
        new_password: The desired new password.
    """

    current_password: str = Field(..., min_length=8, max_length=128)
    new_password: str = Field(..., min_length=8, max_length=128)


# --- Response Schemas ---

class TokenResponse(BaseModel):
    """Schema for JWT token response.

    Attributes:
        access_token: JWT access token for API authentication.
        refresh_token: JWT refresh token for obtaining new access tokens.
        token_type: Token type, always "bearer".
    """

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    """Schema for refresh token request.

    Attributes:
        refresh_token: The refresh token to exchange for a new access token.
    """

    refresh_token: str


class UserResponse(BaseModel):
    """Schema for user information in API responses.

    Attributes:
        id: User primary key.
        username: Display name.
        email: Email address.
        avatar_url: Avatar image URL, if set.
        created_at: Account creation timestamp.
        updated_at: Last update timestamp.
    """

    id: int
    username: str
    email: str
    avatar_url: str | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
