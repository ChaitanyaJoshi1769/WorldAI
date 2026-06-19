"""API routes for Auth Service."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from auth.database import get_db
from auth.schemas import (
    UserCreate,
    UserLogin,
    UserResponse,
    TokenResponse,
    OrganizationCreate,
    OrganizationResponse,
    APIKeyCreate,
    APIKeyCreateResponse,
    APIKeyResponse,
    ErrorResponse,
)
from auth.services import UserService, AuthService, OrganizationService, APIKeyService
from auth.security import verify_access_token, verify_refresh_token, hash_api_key

router = APIRouter(prefix="/api/v1", tags=["auth"])


@router.post(
    "/auth/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    responses={400: {"model": ErrorResponse}},
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    """Register a new user."""
    try:
        user = UserService.create_user(db, user_data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    access_token, refresh_token, expires_in = AuthService.create_tokens(user.id)
    AuthService.create_session(db, user.id, hash_api_key(access_token))

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=expires_in,
    )


@router.post(
    "/auth/login",
    response_model=TokenResponse,
    responses={401: {"model": ErrorResponse}},
)
def login(
    credentials: UserLogin,
    db: Session = Depends(get_db),
):
    """Login with email and password."""
    user = AuthService.authenticate_user(db, credentials.email, credentials.password)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    UserService.set_user_last_login(db, user.id)
    access_token, refresh_token, expires_in = AuthService.create_tokens(user.id)
    AuthService.create_session(db, user.id, hash_api_key(access_token))

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=expires_in,
    )


@router.post(
    "/auth/refresh",
    response_model=TokenResponse,
    responses={401: {"model": ErrorResponse}},
)
def refresh_token(
    token_data: dict,
    db: Session = Depends(get_db),
):
    """Refresh access token using refresh token."""
    refresh_token_str = token_data.get("refresh_token")

    if not refresh_token_str:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token required",
        )

    user_id = verify_refresh_token(refresh_token_str)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    access_token, new_refresh_token, expires_in = AuthService.create_tokens(user_id)

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        expires_in=expires_in,
    )


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    token: str = Depends(lambda: None),
    db: Session = Depends(get_db),
):
    """Logout user."""
    return {"message": "Logged out successfully"}


@router.get("/users/me", response_model=UserResponse)
def get_current_user(
    token: str,
    db: Session = Depends(get_db),
):
    """Get current authenticated user."""
    user_id = verify_access_token(token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    user = UserService.get_user(db, user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return user


@router.get("/users/{user_id}", response_model=UserResponse)
def get_user(
    user_id: str,
    db: Session = Depends(get_db),
):
    """Get a user by ID."""
    from uuid import UUID

    try:
        user_uuid = UUID(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid user ID format",
        )

    user = UserService.get_user(db, user_uuid)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    return user


@router.post(
    "/organizations",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_organization(
    org_data: OrganizationCreate,
    token: str = Depends(lambda: None),
    db: Session = Depends(get_db),
):
    """Create a new organization."""
    user_id = verify_access_token(token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    try:
        org = OrganizationService.create_organization(db, org_data, user_id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )

    return org


@router.get("/organizations/{org_id}", response_model=OrganizationResponse)
def get_organization(
    org_id: str,
    db: Session = Depends(get_db),
):
    """Get an organization by ID."""
    from uuid import UUID

    try:
        org_uuid = UUID(org_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid organization ID format",
        )

    org = OrganizationService.get_organization(db, org_uuid)

    if not org:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found",
        )

    return org


@router.post(
    "/organizations/{org_id}/api-keys",
    response_model=APIKeyCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_api_key(
    org_id: str,
    key_data: APIKeyCreate,
    token: str = Depends(lambda: None),
    db: Session = Depends(get_db),
):
    """Create a new API key."""
    from uuid import UUID

    user_id = verify_access_token(token)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )

    try:
        org_uuid = UUID(org_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid organization ID format",
        )

    db_key, api_key = APIKeyService.create_api_key(db, user_id, org_uuid, key_data)

    return APIKeyCreateResponse(
        id=db_key.id,
        name=db_key.name,
        key_preview=db_key.key_preview,
        key=api_key,
        permissions=db_key.permissions.split(",") if db_key.permissions else [],
        created_at=db_key.created_at,
        last_used_at=db_key.last_used_at,
        expires_at=db_key.expires_at,
    )


@router.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "atlas-auth"}
