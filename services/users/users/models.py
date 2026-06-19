"""Database models for Users Service."""

from sqlalchemy import Column, String, Text, DateTime, UUID, ForeignKey, Boolean, JSON, func, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from users.database import Base


class UserProfile(Base):
    """Extended user profile information."""
    __tablename__ = "user_profiles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)

    bio = Column(Text, nullable=True)
    avatar_url = Column(Text, nullable=True)
    location = Column(String(255), nullable=True)
    website = Column(String(255), nullable=True)
    github_username = Column(String(255), nullable=True)
    twitter_username = Column(String(255), nullable=True)
    linkedin_profile = Column(String(255), nullable=True)

    preferences = Column(JSON, default={}, nullable=False)
    settings = Column(JSON, default={}, nullable=False)

    is_public = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    verified_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<UserProfile {self.user_id}>"


class UserNotificationPreferences(Base):
    """User notification preferences."""
    __tablename__ = "user_notification_preferences"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=False, unique=True, index=True)

    email_notifications = Column(Boolean, default=True)
    email_marketing = Column(Boolean, default=True)
    email_digest = Column(Boolean, default=True)
    push_notifications = Column(Boolean, default=True)
    sms_notifications = Column(Boolean, default=False)

    notify_on_login = Column(Boolean, default=True)
    notify_on_security_alert = Column(Boolean, default=True)
    notify_on_team_invite = Column(Boolean, default=True)
    notify_on_project_update = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<UserNotificationPreferences {self.user_id}>"


class UserSession(Base):
    """User activity sessions (distinct from auth sessions)."""
    __tablename__ = "user_sessions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    ip_address = Column(String(45), nullable=True)
    user_agent = Column(Text, nullable=True)
    device_name = Column(String(255), nullable=True)
    browser = Column(String(255), nullable=True)
    os = Column(String(255), nullable=True)

    last_activity_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    ended_at = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index('idx_user_sessions_user_id_active', 'user_id', 'ended_at'),
    )

    def __repr__(self):
        return f"<UserSession {self.user_id}>"
