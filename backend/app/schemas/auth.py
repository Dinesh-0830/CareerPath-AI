"""Pydantic schemas for authentication, registration, and account management."""

from datetime import datetime
from typing import Optional
import uuid

from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    role: str = Field(default="student", pattern="^(student|mentor)$")
    branch_code: Optional[str] = Field(default="CSE", max_length=32)
    college_name: Optional[str] = Field(default=None, max_length=255)
    current_year: int = Field(default=1, ge=1, le=4)
    graduation_year: int = Field(default=2028, ge=2024, le=2035)
    preferred_language: str = Field(default="en", pattern="^(en|te)$")


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str = Field(..., min_length=16, max_length=256)
    new_password: str = Field(..., min_length=8, max_length=128)


class VerifyEmailRequest(BaseModel):
    token: str = Field(..., min_length=16, max_length=256)


class UserSummary(BaseModel):
    id: uuid.UUID
    email: EmailStr
    full_name: str
    role: str
    is_active: bool
    is_email_verified: bool
    avatar_url: Optional[str] = None
    preferred_language: str
    last_login_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class AuthTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserSummary
    email_verification_demo_token: Optional[str] = None
