"""Database models for Editor Service."""

from sqlalchemy import Column, String, Text, DateTime, UUID, ForeignKey, Integer, Float, Boolean, JSON, func
from sqlalchemy.orm import declarative_base
import uuid

Base = declarative_base()


class Scene(Base):
    """3D Scene model."""
    __tablename__ = "scenes"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    world_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    organization_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    version = Column(Integer, default=1)
    is_published = Column(Boolean, default=False)

    metadata = Column(JSON, default={})
    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<Scene {self.name}>"


class SceneObject(Base):
    """3D Object in a scene."""
    __tablename__ = "scene_objects"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    scene_id = Column(UUID(as_uuid=True), ForeignKey("scenes.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    object_type = Column(String(50), nullable=False)  # mesh, light, camera, etc.

    parent_id = Column(UUID(as_uuid=True), ForeignKey("scene_objects.id", ondelete="SET NULL"), nullable=True)

    position = Column(JSON, nullable=False)  # {x, y, z}
    rotation = Column(JSON, nullable=False)  # {x, y, z, w}
    scale = Column(JSON, nullable=False)     # {x, y, z}

    properties = Column(JSON, default={})
    metadata = Column(JSON, default={})

    is_active = Column(Boolean, default=True)
    is_locked = Column(Boolean, default=False)
    is_visible = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<SceneObject {self.name}>"


class SceneVersion(Base):
    """Version history for scenes."""
    __tablename__ = "scene_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    scene_id = Column(UUID(as_uuid=True), ForeignKey("scenes.id", ondelete="CASCADE"), nullable=False, index=True)

    version_number = Column(Integer, nullable=False)
    description = Column(Text, nullable=True)
    scene_data = Column(JSON, nullable=False)  # Full scene snapshot

    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<SceneVersion {self.scene_id} v{self.version_number}>"


class SceneOperation(Base):
    """Operation log for real-time collaboration (CRDT)."""
    __tablename__ = "scene_operations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    scene_id = Column(UUID(as_uuid=True), ForeignKey("scenes.id", ondelete="CASCADE"), nullable=False, index=True)

    operation_type = Column(String(50), nullable=False)  # create, update, delete, move, rotate, etc.
    object_id = Column(UUID(as_uuid=True), nullable=True)

    data = Column(JSON, nullable=False)  # Operation details
    timestamp = Column(Float, nullable=False)  # For CRDT ordering

    user_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<SceneOperation {self.operation_type}>"


class SceneComment(Base):
    """Comments and annotations on scenes."""
    __tablename__ = "scene_comments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    scene_id = Column(UUID(as_uuid=True), ForeignKey("scenes.id", ondelete="CASCADE"), nullable=False, index=True)
    object_id = Column(UUID(as_uuid=True), ForeignKey("scene_objects.id", ondelete="CASCADE"), nullable=True)

    text = Column(Text, nullable=False)
    position = Column(JSON, nullable=True)  # 3D position of comment

    user_id = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<SceneComment {self.id}>"
