"""Database models for Simulation Service."""

from sqlalchemy import Column, String, Text, DateTime, UUID, ForeignKey, Integer, Float, Boolean, JSON, Enum as SQLEnum, func
from sqlalchemy.orm import declarative_base
import uuid
from enum import Enum

Base = declarative_base()


class SimulationStatus(str, Enum):
    """Simulation status."""
    INITIALIZING = "initializing"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class World(Base):
    """World/Environment model."""
    __tablename__ = "worlds"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    organization_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    width = Column(Float, default=100.0)
    height = Column(Float, default=100.0)
    depth = Column(Float, default=100.0)

    gravity = Column(JSON, default={"x": 0, "y": 0, "z": -9.8})
    timestep = Column(Float, default=0.01)

    is_public = Column(Boolean, default=False)
    is_template = Column(Boolean, default=False)

    version = Column(Integer, default=1)
    scene_data = Column(JSON, default={})
    metadata = Column(JSON, default={})

    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)

    def __repr__(self):
        return f"<World {self.name}>"


class Simulation(Base):
    """Running simulation instance."""
    __tablename__ = "simulations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    world_id = Column(UUID(as_uuid=True), ForeignKey("worlds.id", ondelete="CASCADE"), nullable=False, index=True)
    organization_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    status = Column(SQLEnum(SimulationStatus), default=SimulationStatus.INITIALIZING, nullable=False, index=True)

    current_time = Column(Float, default=0.0)
    current_step = Column(Integer, default=0)
    max_steps = Column(Integer, nullable=True)

    is_deterministic = Column(Boolean, default=True)
    seed = Column(Integer, nullable=True)

    state_data = Column(JSON, default={}, nullable=False)
    metrics = Column(JSON, default={}, nullable=False)

    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    paused_at = Column(DateTime(timezone=True), nullable=True)

    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<Simulation {self.id}>"


class StateSnapshot(Base):
    """Snapshot of simulation state."""
    __tablename__ = "state_snapshots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    simulation_id = Column(UUID(as_uuid=True), ForeignKey("simulations.id", ondelete="CASCADE"), nullable=False, index=True)

    step = Column(Integer, nullable=False)
    time = Column(Float, nullable=False)

    state_data = Column(JSON, nullable=False)
    metrics = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<StateSnapshot {self.simulation_id} step {self.step}>"


class Agent(Base):
    """Agent in simulation."""
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    simulation_id = Column(UUID(as_uuid=True), ForeignKey("simulations.id", ondelete="CASCADE"), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    agent_type = Column(String(50), nullable=False)  # robot, npc, vehicle, etc.

    position = Column(JSON, nullable=True)  # {x, y, z}
    rotation = Column(JSON, nullable=True)  # {x, y, z, w}
    velocity = Column(JSON, nullable=True)

    config = Column(JSON, default={})
    observations = Column(JSON, default={})
    actions = Column(JSON, default={})

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<Agent {self.name}>"
