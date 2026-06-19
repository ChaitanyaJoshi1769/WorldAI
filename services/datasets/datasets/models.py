"""Database models for Datasets Service."""

from sqlalchemy import Column, String, Text, DateTime, UUID, ForeignKey, Integer, BigInteger, Boolean, JSON, Enum as SQLEnum, func
from sqlalchemy.orm import declarative_base
import uuid
from enum import Enum
from datetime import datetime

Base = declarative_base()


class DatasetType(str, Enum):
    """Types of datasets."""
    IMAGES = "images"
    VIDEO = "video"
    POINT_CLOUD = "point_cloud"
    MESH = "mesh"
    TEXT = "text"
    SENSOR = "sensor"
    MOTION_CAPTURE = "motion_capture"
    SYNTHETIC = "synthetic"
    MIXED = "mixed"


class DatasetStatus(str, Enum):
    """Dataset status."""
    CREATING = "creating"
    ACTIVE = "active"
    ARCHIVED = "archived"
    DELETED = "deleted"


class Dataset(Base):
    """Dataset model."""
    __tablename__ = "datasets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    organization_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    dataset_type = Column(SQLEnum(DatasetType), nullable=False)
    status = Column(SQLEnum(DatasetStatus), default=DatasetStatus.CREATING, nullable=False)

    storage_path = Column(String(512), nullable=False)
    size_bytes = Column(BigInteger, default=0)
    record_count = Column(Integer, default=0)
    file_count = Column(Integer, default=0)

    version = Column(Integer, default=1)
    is_public = Column(Boolean, default=False)

    metadata = Column(JSON, default={}, nullable=False)
    tags = Column(JSON, default=[], nullable=False)

    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<Dataset {self.name}>"


class DatasetVersion(Base):
    """Dataset version tracking."""
    __tablename__ = "dataset_versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True)

    version_number = Column(Integer, nullable=False)
    storage_path = Column(String(512), nullable=False)
    size_bytes = Column(BigInteger, default=0)
    record_count = Column(Integer, default=0)

    description = Column(Text, nullable=True)
    changes = Column(JSON, nullable=True)

    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<DatasetVersion {self.dataset_id} v{self.version_number}>"


class DatasetValidation(Base):
    """Dataset validation results."""
    __tablename__ = "dataset_validations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True)
    dataset_version = Column(Integer, nullable=False)

    total_records = Column(Integer, default=0)
    valid_records = Column(Integer, default=0)
    invalid_records = Column(Integer, default=0)

    errors = Column(JSON, default=[], nullable=False)
    warnings = Column(JSON, default=[], nullable=False)

    is_valid = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<DatasetValidation {self.dataset_id}>"


class DatasetSplit(Base):
    """Dataset train/test splits."""
    __tablename__ = "dataset_splits"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    dataset_id = Column(UUID(as_uuid=True), ForeignKey("datasets.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    split_type = Column(String(50), nullable=False)  # train, test, val, etc.

    record_count = Column(Integer, default=0)
    size_bytes = Column(BigInteger, default=0)
    storage_path = Column(String(512), nullable=False)

    indices = Column(JSON, nullable=True)  # Record indices in split

    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<DatasetSplit {self.dataset_id} - {self.split_type}>"
