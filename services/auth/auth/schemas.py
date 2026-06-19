"""Pydantic schemas for Auth Service."""

from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from uuid import UUID
from typing import Optional


class UserCreate(BaseModel):
    """User creation schema."""
    email: EmailStr = Field(..., description="User email address")
    username: str = Field(..., min_length=3, max_length=255, description="Unique username")
    password: str = Field(..., min_length=8, max_length=255, description="User password")
    first_name: Optional[str] = Field(None, max_length=255)
    last_name: Optional[str] = Field(None, max_length=255)

    @field_validator('username')
    @classmethod
    def username_alphanumeric(cls, v):
        assert v.isalnum() or '_' in v, 'Username must be alphanumeric or contain underscores'
        return v

    @field_validator('password')
    @classmethod
    def password_strength(cls, v):
        has_upper = any(c.isupper() for c in v)
        has_lower = any(c.islower() for c in v)
        has_digit = any(c.isdigit() for c in v)
        has_special = any(not c.isalnum() for c in v)

        assert has_upper, 'Password must contain at least one uppercase letter'
        assert has_lower, 'Password must contain at least one lowercase letter'
        assert has_digit, 'Password must contain at least one digit'
        assert has_special, 'Password must contain at least one special character'
        return v


class UserLogin(BaseModel):
    """User login schema."""
    email: EmailStr = Field(..., description="User email address")
    password: str = Field(..., description="User password")


class UserResponse(BaseModel):
    """User response schema."""
    id: UUID
    email: str
    username: str
    first_name: Optional[str]
    last_name: Optional[str]
    avatar_url: Optional[str]
    bio: Optional[str]
    role: str
    email_verified: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    """Token response schema."""
    access_token: str = Field(..., description="JWT access token")
    refresh_token: Optional[str] = Field(None, description="JWT refresh token")
    token_type: str = Field(default="bearer", description="Token type")
    expires_in: int = Field(..., description="Token expiration time in seconds")


class TokenPayload(BaseModel):
    """JWT token payload."""
    sub: UUID = Field(..., description="Subject (user ID)")
    exp: int = Field(..., description="Expiration timestamp")
    iat: int = Field(..., description="Issued at timestamp")
    type: str = Field(..., description="Token type (access or refresh)")


class PasswordReset(BaseModel):
    """Password reset request schema."""
    email: EmailStr = Field(..., description="User email address")


class PasswordResetConfirm(BaseModel):
    """Password reset confirmation schema."""
    token: str = Field(..., description="Reset token from email")
    new_password: str = Field(..., min_length=8, description="New password")
    confirm_password: str = Field(..., description="Confirm password")

    @field_validator('confirm_password')
    @classmethod
    def passwords_match(cls, v, info):
        if info.data.get('new_password') != v:
            raise ValueError('Passwords do not match')
        return v


class OrganizationCreate(BaseModel):
    """Organization creation schema."""
    name: str = Field(..., min_length=1, max_length=255)
    slug: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    website: Optional[str] = None


class OrganizationResponse(BaseModel):
    """Organization response schema."""
    id: UUID
    name: str
    slug: str
    description: Optional[str]
    logo_url: Optional[str]
    website: Optional[str]
    subscription_tier: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class APIKeyCreate(BaseModel):
    """API key creation schema."""
    name: str = Field(..., min_length=1, max_length=255)
    permissions: list[str] = Field(default=[], description="List of permissions")
    expires_at: Optional[datetime] = Field(None, description="Expiration timestamp")


class APIKeyResponse(BaseModel):
    """API key response schema."""
    id: UUID
    name: str
    key_preview: str
    permissions: list[str]
    created_at: datetime
    last_used_at: Optional[datetime]
    expires_at: Optional[datetime]

    class Config:
        from_attributes = True


class APIKeyCreateResponse(APIKeyResponse):
    """API key creation response with full key."""
    key: str = Field(..., description="Full API key (only shown once)")


class SessionResponse(BaseModel):
    """Session response schema."""
    id: UUID
    user_id: UUID
    device_info: Optional[str]
    ip_address: Optional[str]
    expires_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class ErrorResponse(BaseModel):
    """Error response schema."""
    code: str = Field(..., description="Error code")
    message: str = Field(..., description="Error message")
    details: Optional[dict] = Field(None, description="Additional error details")
