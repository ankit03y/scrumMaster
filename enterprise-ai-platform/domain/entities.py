"""
Domain entities for the Enterprise AI Platform.
These are pure business objects without infrastructure dependencies.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field


class EntityType(str, Enum):
    """Types of entities in the system."""
    USER = "user"
    TEAM = "team"
    ORGANIZATION = "organization"
    AGENT = "agent"
    TASK = "task"
    CONVERSATION = "conversation"


class MemoryType(str, Enum):
    """Types of memory storage."""
    SHORT_TERM = "short_term"  # Redis - recent context
    LONG_TERM = "long_term"    # PostgreSQL - persistent data
    KNOWLEDGE = "knowledge"    # Vector DB - semantic search


class User(BaseModel):
    """User entity representing an employee in the enterprise."""
    id: str = Field(..., description="Unique user identifier")
    email: str = Field(..., description="User email address")
    name: str = Field(..., description="Full name")
    team_id: Optional[str] = Field(None, description="Associated team ID")
    organization_id: str = Field(..., description="Organization ID")
    role: str = Field(default="engineer", description="User role")
    preferences: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class Team(BaseModel):
    """Team entity for grouping users."""
    id: str = Field(..., description="Unique team identifier")
    name: str = Field(..., description="Team name")
    organization_id: str = Field(..., description="Organization ID")
    members: List[str] = Field(default_factory=list, description="List of user IDs")
    scrum_master_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Organization(BaseModel):
    """Organization entity representing a company or division."""
    id: str = Field(..., description="Unique organization identifier")
    name: str = Field(..., description="Organization name")
    settings: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class AgentType(str, Enum):
    """Types of AI agents available in the platform."""
    SCRUM_MASTER = "scrum_master"
    KNOWLEDGE = "knowledge"
    JIRA = "jira"
    REPORTING = "reporting"
    DEVOPS = "devops"
    CODE_REVIEW = "code_review"
    INCIDENT_MANAGER = "incident_manager"
    RELEASE_MANAGER = "release_manager"


class Agent(BaseModel):
    """Agent entity representing an AI agent instance."""
    id: str = Field(..., description="Unique agent identifier")
    name: str = Field(..., description="Agent display name")
    agent_type: AgentType = Field(..., description="Type of agent")
    description: str = Field(..., description="Agent description")
    capabilities: List[str] = Field(default_factory=list)
    configuration: Dict[str, Any] = Field(default_factory=dict)
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class ConversationMessage(BaseModel):
    """A single message in a conversation."""
    id: str = Field(..., description="Unique message identifier")
    conversation_id: str = Field(..., description="Parent conversation ID")
    sender_id: str = Field(..., description="ID of the sender (user or agent)")
    sender_type: str = Field(..., description="Type of sender: user or agent")
    content: str = Field(..., description="Message content")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Conversation(BaseModel):
    """Conversation entity for tracking multi-turn dialogues."""
    id: str = Field(..., description="Unique conversation identifier")
    participant_ids: List[str] = Field(default_factory=list)
    agent_id: str = Field(..., description="Associated agent ID")
    topic: Optional[str] = None
    status: str = Field(default="active", description="active, archived, closed")
    messages: List[ConversationMessage] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class TaskStatus(str, Enum):
    """Task status values."""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    DONE = "done"


class Task(BaseModel):
    """Task entity representing work items (e.g., Jira issues)."""
    id: str = Field(..., description="Unique task identifier")
    external_id: Optional[str] = Field(None, description="External system ID (e.g., Jira key)")
    title: str = Field(..., description="Task title")
    description: Optional[str] = None
    status: TaskStatus = Field(default=TaskStatus.TODO)
    assignee_id: Optional[str] = None
    reporter_id: Optional[str] = None
    team_id: Optional[str] = None
    priority: str = Field(default="medium")
    due_date: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class MemoryEntry(BaseModel):
    """Memory entry for storing user/team/organization knowledge."""
    id: str = Field(..., description="Unique memory entry identifier")
    entity_id: str = Field(..., description="ID of the associated entity")
    entity_type: EntityType = Field(..., description="Type of entity")
    memory_type: MemoryType = Field(..., description="Type of memory")
    content: str = Field(..., description="Memory content")
    embedding: Optional[List[float]] = Field(None, description="Vector embedding for semantic search")
    metadata: Dict[str, Any] = Field(default_factory=dict)
    expires_at: Optional[datetime] = None  # For short-term memory
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Event(BaseModel):
    """Event entity for event-driven architecture."""
    id: str = Field(..., description="Unique event identifier")
    event_type: str = Field(..., description="Type of event")
    source: str = Field(..., description="Event source (agent, service, etc.)")
    payload: Dict[str, Any] = Field(..., description="Event data")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    correlation_id: Optional[str] = None
    causation_id: Optional[str] = None
