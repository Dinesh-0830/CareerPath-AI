"""Authentication routes: register, login, logout, forgot/reset password, verify email, me, delete."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.security import (
    create_access_token,
    generate_secure_token,
    get_current_user,
    hash_password,
    hash_token,
    rate_limit_auth,
    verify_password,
)
from app.db.session import get_db
from app.models.user import (
    Branch,
    EmailVerificationToken,
    PasswordResetToken,
    StudentProfile,
    User,
)
from app.schemas.auth import (
    AuthTokenResponse,
    ForgotPasswordRequest,
    LoginRequest,
    RegisterRequest,
    ResetPasswordRequest,
    UserSummary,
    VerifyEmailRequest,
)
from app.services.audit import record_audit


router = APIRouter(prefix="/api/auth", tags=["Authentication"])
settings = get_settings()


@router.post("/register", response_model=AuthTokenResponse, status_code=status.HTTP_201_CREATED)
def register(
    payload: RegisterRequest,
    request: Request,
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_auth),
):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists.",
        )

    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.password),
        role=payload.role,
        is_active=True,
        is_email_verified=False,
        preferred_language=payload.preferred_language,
        last_login_at=datetime.now(timezone.utc),
    )
    db.add(user)
    db.flush()

    if payload.role == "student":
        branch = None
        if payload.branch_code:
            branch = db.query(Branch).filter(Branch.code == payload.branch_code.upper()).first()
        profile = StudentProfile(
            user_id=user.id,
            branch_id=branch.id if branch else None,
            college_name=payload.college_name,
            degree="B.Tech",
            current_year=payload.current_year,
            graduation_year=payload.graduation_year,
            profile_completion=30 if branch else 20,
        )
        db.add(profile)

    raw_verify, verify_hash = generate_secure_token()
    db.add(
        EmailVerificationToken(
            user_id=user.id,
            token_hash=verify_hash,
            expires_at=datetime.now(timezone.utc) + timedelta(hours=24),
        )
    )
    db.commit()
    db.refresh(user)

    record_audit(
        db,
        action="user_registered",
        resource_type="user",
        resource_id=str(user.id),
        actor_user_id=user.id,
        actor_email=user.email,
        details={"role": user.role},
        request=request,
    )

    token = create_access_token(subject=str(user.id), role=user.role)
    return AuthTokenResponse(
        access_token=token,
        user=UserSummary.model_validate(user),
        email_verification_demo_token=raw_verify if settings.ENVIRONMENT != "production" else None,
    )


@router.post("/login", response_model=AuthTokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_auth),
):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated.",
        )

    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(user)

    record_audit(
        db,
        action="user_login",
        resource_type="user",
        resource_id=str(user.id),
        actor_user_id=user.id,
        actor_email=user.email,
        request=request,
    )

    token = create_access_token(subject=str(user.id), role=user.role)
    return AuthTokenResponse(access_token=token, user=UserSummary.model_validate(user))


@router.post("/logout")
def logout(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record_audit(
        db,
        action="user_logout",
        resource_type="user",
        resource_id=str(current_user.id),
        actor_user_id=current_user.id,
        actor_email=current_user.email,
        request=request,
    )
    return {"message": "Logged out successfully."}


@router.post("/forgot-password")
def forgot_password(
    payload: ForgotPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_auth),
):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    demo_token = None
    if user:
        raw_token, token_digest = generate_secure_token()
        db.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=token_digest,
                expires_at=datetime.now(timezone.utc) + timedelta(minutes=30),
            )
        )
        db.commit()
        record_audit(
            db,
            action="password_reset_requested",
            resource_type="user",
            resource_id=str(user.id),
            actor_user_id=user.id,
            actor_email=user.email,
            request=request,
        )
        if settings.ENVIRONMENT != "production":
            demo_token = raw_token

    response = {
        "message": "If an account exists for that email, password reset instructions have been generated.",
    }
    if demo_token:
        response["demo_reset_token"] = demo_token
        response["demo_note"] = "SMTP is not configured; reset token returned for local demo testing only."
    return response


@router.post("/reset-password")
def reset_password(
    payload: ResetPasswordRequest,
    request: Request,
    db: Session = Depends(get_db),
    _: None = Depends(rate_limit_auth),
):
    token_digest = hash_token(payload.token)
    record = (
        db.query(PasswordResetToken)
        .filter(
            PasswordResetToken.token_hash == token_digest,
            PasswordResetToken.used == False,  # noqa: E712
        )
        .first()
    )
    now = datetime.now(timezone.utc)
    if not record:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or already used reset token.")

    expires_at = record.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at < now:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Reset token has expired.")

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    user.password_hash = hash_password(payload.new_password)
    record.used = True
    db.commit()

    record_audit(
        db,
        action="password_reset_completed",
        resource_type="user",
        resource_id=str(user.id),
        actor_user_id=user.id,
        actor_email=user.email,
        request=request,
    )
    return {"message": "Password updated successfully. You can now sign in."}


@router.post("/verify-email")
def verify_email(
    payload: VerifyEmailRequest,
    db: Session = Depends(get_db),
):
    token_digest = hash_token(payload.token)
    record = (
        db.query(EmailVerificationToken)
        .filter(
            EmailVerificationToken.token_hash == token_digest,
            EmailVerificationToken.used == False,  # noqa: E712
        )
        .first()
    )
    if not record:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or used verification token.")

    user = db.query(User).filter(User.id == record.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found.")

    user.is_email_verified = True
    record.used = True
    db.commit()
    return {"message": "Email verified successfully."}


@router.get("/me", response_model=UserSummary)
def get_me(current_user: User = Depends(get_current_user)):
    return UserSummary.model_validate(current_user)


@router.delete("/account")
def delete_my_account(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user_id = current_user.id
    user_email = current_user.email
    record_audit(
        db,
        action="account_deleted",
        resource_type="user",
        resource_id=str(user_id),
        actor_user_id=user_id,
        actor_email=user_email,
        request=request,
    )
    db.delete(current_user)
    db.commit()
    return {"message": "Your account and associated personal data have been permanently deleted."}
