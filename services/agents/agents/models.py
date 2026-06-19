"""Agent models for deployment and coordination."""

from sqlalchemy import Column, String, Text, DateTime, UUID, ForeignKey, Integer, Boolean, JSON, func
from sqlalchemy.orm import declarative_base
import uuid

Base = declarative_base()


class Agent(Base):
    """Deployed AI agent."""
    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    organization_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    policy_model_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    memory_collection_id = Column(UUID(as_uuid=True), nullable=True)

    tools = Column(JSON, default=[], nullable=False)  # Available tools
    config = Column(JSON, default={}, nullable=False)

    status = Column(String(50), default="idle")  # idle, running, paused, deployed
    deployment_type = Column(String(50))  # local, cloud, kubernetes
    deployment_url = Column(String(512), nullable=True)

    is_active = Column(Boolean, default=True)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=func.now(), onupdate=func.now(), nullable=False)

    def __repr__(self):
        return f"<Agent {self.name}>"


class AgentMemory(Base):
    """Agent persistent memory."""
    __tablename__ = "agent_memories"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False, index=True)

    memory_type = Column(String(50))  # episodic, semantic, procedural
    content = Column(Text, nullable=False)
    embedding = Column(JSON, nullable=True)  # Vector embedding

    importance_score = Column(Integer, default=0)  # For memory prioritization
    access_count = Column(Integer, default=0)
    last_accessed_at = Column(DateTime(timezone=True), nullable=True)

    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<AgentMemory {self.agent_id}>"


class MultiAgentGroup(Base):
    """Group of agents for multi-agent coordination."""
    __tablename__ = "multi_agent_groups"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    organization_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)

    agents = Column(JSON, nullable=False)  # List of agent IDs
    coordination_type = Column(String(50))  # hierarchical, peer, mixed
    communication_protocol = Column(String(50))  # message_passing, shared_memory

    config = Column(JSON, default={})
    created_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<MultiAgentGroup {self.name}>"


class AgentAction(Base):
    """Logged agent actions."""
    __tablename__ = "agent_actions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id", ondelete="CASCADE"), nullable=False, index=True)

    action_type = Column(String(50), nullable=False)
    parameters = Column(JSON, nullable=False)
    result = Column(JSON, nullable=True)

    success = Column(Boolean, default=False)
    error_message = Column(Text, nullable=True)

    executed_at = Column(DateTime(timezone=True), default=func.now(), nullable=False)

    def __repr__(self):
        return f"<AgentAction {self.action_type}>"
