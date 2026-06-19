"""Business logic services for Auth Service."""

from uuid import UUID
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_

from auth.models import User, Organization, Session as DBSession, APIKey, UserStatus
from auth.schemas import UserCreate, OrganizationCreate, APIKeyCreate
from auth.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    generate_api_key,
    hash_api_key,
    get_api_key_preview,
)


class UserService:
    """User management service."""

    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """Create a new user."""
        existing_user = db.query(User).filter(
            (User.email == user_data.email) | (User.username == user_data.username)
        ).first()

        if existing_user:
            raise ValueError("User with this email or username already exists")

        user = User(
            email=user_data.email,
            username=user_data.username,
            password_hash=hash_password(user_data.password),
            first_name=user_data.first_name,
            last_name=user_data.last_name,
        )

        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def get_user(db: Session, user_id: UUID) -> User | None:
        """Get a user by ID."""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User | None:
        """Get a user by email."""
        return db.query(User).filter(User.email == email).first()

    @staticmethod
    def get_user_by_username(db: Session, username: str) -> User | None:
        """Get a user by username."""
        return db.query(User).filter(User.username == username).first()

    @staticmethod
    def update_user(db: Session, user_id: UUID, **kwargs) -> User | None:
        """Update a user."""
        user = UserService.get_user(db, user_id)
        if not user:
            return None

        for key, value in kwargs.items():
            if hasattr(user, key) and value is not None:
                setattr(user, key, value)

        db.commit()
        db.refresh(user)
        return user

    @staticmethod
    def set_user_last_login(db: Session, user_id: UUID) -> None:
        """Update user's last login timestamp."""
        user = UserService.get_user(db, user_id)
        if user:
            user.last_login_at = datetime.now(timezone.utc)
            db.commit()

    @staticmethod
    def verify_user_email(db: Session, user_id: UUID) -> None:
        """Mark user email as verified."""
        user = UserService.get_user(db, user_id)
        if user:
            user.email_verified = True
            user.verified_at = datetime.now(timezone.utc)
            db.commit()


class OrganizationService:
    """Organization management service."""

    @staticmethod
    def create_organization(
        db: Session,
        org_data: OrganizationCreate,
        owner_id: UUID,
    ) -> Organization:
        """Create a new organization."""
        existing_org = db.query(Organization).filter(
            Organization.slug == org_data.slug
        ).first()

        if existing_org:
            raise ValueError("Organization with this slug already exists")

        org = Organization(
            name=org_data.name,
            slug=org_data.slug,
            description=org_data.description,
            website=org_data.website,
            owner_id=owner_id,
        )

        db.add(org)
        db.commit()
        db.refresh(org)
        return org

    @staticmethod
    def get_organization(db: Session, org_id: UUID) -> Organization | None:
        """Get an organization by ID."""
        return db.query(Organization).filter(Organization.id == org_id).first()

    @staticmethod
    def get_organization_by_slug(db: Session, slug: str) -> Organization | None:
        """Get an organization by slug."""
        return db.query(Organization).filter(Organization.slug == slug).first()


class AuthService:
    """Authentication service."""

    @staticmethod
    def authenticate_user(
        db: Session,
        email: str,
        password: str,
    ) -> User | None:
        """Authenticate a user with email and password."""
        user = UserService.get_user_by_email(db, email)

        if not user or user.status != UserStatus.ACTIVE:
            return None

        if not verify_password(password, user.password_hash):
            return None

        return user

    @staticmethod
    def create_tokens(user_id: UUID) -> tuple[str, str, int]:
        """Create access and refresh tokens for a user."""
        access_token, access_expires = create_access_token(user_id)
        refresh_token, refresh_expires = create_refresh_token(user_id)

        expires_in = int((access_expires - datetime.now(timezone.utc)).total_seconds())

        return access_token, refresh_token, expires_in

    @staticmethod
    def create_session(
        db: Session,
        user_id: UUID,
        token_hash: str,
        ip_address: str | None = None,
        device_info: str | None = None,
    ) -> DBSession:
        """Create a new user session."""
        session = DBSession(
            user_id=user_id,
            token_hash=token_hash,
            ip_address=ip_address,
            device_info=device_info,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )

        db.add(session)
        db.commit()
        db.refresh(session)
        return session

    @staticmethod
    def get_session(db: Session, session_id: UUID) -> DBSession | None:
        """Get a session by ID."""
        return db.query(DBSession).filter(
            and_(
                DBSession.id == session_id,
                DBSession.revoked_at.is_(None),
                DBSession.expires_at > datetime.now(timezone.utc),
            )
        ).first()

    @staticmethod
    def revoke_session(db: Session, session_id: UUID) -> None:
        """Revoke a session."""
        session = db.query(DBSession).filter(DBSession.id == session_id).first()
        if session:
            session.revoked_at = datetime.now(timezone.utc)
            db.commit()

    @staticmethod
    def revoke_all_user_sessions(db: Session, user_id: UUID) -> None:
        """Revoke all sessions for a user."""
        sessions = db.query(DBSession).filter(DBSession.user_id == user_id).all()
        for session in sessions:
            session.revoked_at = datetime.now(timezone.utc)
        db.commit()


class APIKeyService:
    """API key management service."""

    @staticmethod
    def create_api_key(
        db: Session,
        user_id: UUID,
        org_id: UUID,
        key_data: APIKeyCreate,
    ) -> tuple[APIKey, str]:
        """Create a new API key."""
        api_key = generate_api_key()
        key_hash = hash_api_key(api_key)
        key_preview = get_api_key_preview(api_key)

        db_key = APIKey(
            user_id=user_id,
            organization_id=org_id,
            name=key_data.name,
            key_hash=key_hash,
            key_preview=key_preview,
            permissions=",".join(key_data.permissions),
            expires_at=key_data.expires_at,
        )

        db.add(db_key)
        db.commit()
        db.refresh(db_key)

        return db_key, api_key

    @staticmethod
    def get_api_key(db: Session, key_id: UUID) -> APIKey | None:
        """Get an API key by ID."""
        return db.query(APIKey).filter(APIKey.id == key_id).first()

    @staticmethod
    def verify_api_key(db: Session, key_hash: str) -> APIKey | None:
        """Verify an API key hash."""
        key = db.query(APIKey).filter(
            and_(
                APIKey.key_hash == key_hash,
                APIKey.revoked_at.is_(None),
                (APIKey.expires_at.is_(None)) | (APIKey.expires_at > datetime.now(timezone.utc)),
            )
        ).first()

        if key:
            key.last_used_at = datetime.now(timezone.utc)
            db.commit()

        return key

    @staticmethod
    def revoke_api_key(db: Session, key_id: UUID) -> None:
        """Revoke an API key."""
        key = APIKeyService.get_api_key(db, key_id)
        if key:
            key.revoked_at = datetime.now(timezone.utc)
            db.commit()

    @staticmethod
    def list_api_keys(db: Session, user_id: UUID) -> list[APIKey]:
        """List all API keys for a user."""
        return db.query(APIKey).filter(APIKey.user_id == user_id).all()
