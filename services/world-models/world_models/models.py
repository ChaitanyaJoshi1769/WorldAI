"""Database models for World Models Service."""

from sqlalchemy import Column, String, Text, DateTime, UUID, ForeignKey, Integer, Float, Boolean, JSON, Enum as SQLEnum, func
from sqlalchemy.orm import declarative_base
import uuid
from enum import Enum

Base = declarative_base()


class ModelArchitecture(str, Enum):
    """Supported world model architectures."""
    DREAMER_V1 = "dreamer_v1"
    DREAMER_V2 = "dreamer_v2"
    DREAMER_V3 = "dreamer_v3"
    PLANET = "planet"
    GENIE = "genie"
    V_JEPA = "v_jepa"
    JEPA = "jepa"
    LATENT_DIFFUSION = "latent_diffusion"
    DIFFUSION_TRANSFORMER = "diffusion_transformer"
    TRANSFORMER = "transformer"
    RSSM = "rssm"
    NERF = "nerf"
    GAUSSIAN_SPLATS = "gaussian_splats"
    CUSTOM = "custom"


class JobStatus(str, Enum):
    """Training job status."""
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Model(Base):
    """World model."""
    __tablename__ = "models"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    organization_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    architecture = Column(SQLEnum(ModelArchitecture), nullable=False)

    version = Column(Integer, default=1)
    is_public = Column(Boolean, default=False)

    parameters_count = Column(Integer, nullable=True)
    input_shape = Column(JSON, nullable=True)
    output_shape = Column(JSON, nullable=True)

    config = Column(JSON, default={}, nullable=False)
    metadata = Column(JSON, default={}, nullable=False)

    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<Model {self.name}>"


class TrainingJob(Base):
    """Model training job."""
    __tablename__ = "training_jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    model_id = Column(UUID(as_uuid=True), ForeignKey("models.id", ondelete="CASCADE"), nullable=False, index=True)
    dataset_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    organization_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    status = Column(SQLEnum(JobStatus), default=JobStatus.QUEUED, nullable=False, index=True)

    config = Column(JSON, default={}, nullable=False)
    metrics = Column(JSON, default={}, nullable=False)

    epochs_completed = Column(Integer, default=0)
    total_epochs = Column(Integer, default=100)
    steps_completed = Column(Integer, default=0)

    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    cancelled_at = Column(DateTime(timezone=True), nullable=True)

    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<TrainingJob {self.id}>"


class Checkpoint(Base):
    """Model checkpoint during training."""
    __tablename__ = "checkpoints"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    training_job_id = Column(UUID(as_uuid=True), ForeignKey("training_jobs.id", ondelete="CASCADE"), nullable=False, index=True)

    epoch = Column(Integer, nullable=False)
    step = Column(Integer, nullable=False)

    storage_path = Column(String(512), nullable=False)
    size_bytes = Column(Integer, default=0)

    metrics = Column(JSON, default={}, nullable=False)
    is_best = Column(Boolean, default=False)

    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<Checkpoint {self.training_job_id} epoch {self.epoch}>"


class ModelDeployment(Base):
    """Deployed model instance."""
    __tablename__ = "model_deployments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    model_id = Column(UUID(as_uuid=True), ForeignKey("models.id", ondelete="CASCADE"), nullable=False, index=True)
    checkpoint_id = Column(UUID(as_uuid=True), ForeignKey("checkpoints.id", ondelete="CASCADE"), nullable=True)

    name = Column(String(255), nullable=False)
    version = Column(String(50), nullable=False)

    deployment_type = Column(String(50), nullable=False)  # local, cloud, kubernetes, etc.
    deployment_url = Column(String(512), nullable=True)

    status = Column(String(50), default="active")
    replicas = Column(Integer, default=1)

    metrics = Column(JSON, default={}, nullable=False)
    config = Column(JSON, default={}, nullable=False)

    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<ModelDeployment {self.name}>"
