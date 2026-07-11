"""
Repository interfaces (ports) for the Enterprise AI Platform.
These define contracts that infrastructure implementations must fulfill.
"""
from abc import ABC, abstractmethod
from typing import Optional, List, Generic, TypeVar
from datetime import datetime

from domain.entities import (
    User, Team, Organization, Agent, Conversation, 
    Task, MemoryEntry, Event, EntityType, MemoryType
)

T = TypeVar('T')


class Repository(ABC, Generic[T]):
    """Generic repository interface."""
    
    @abstractmethod
    async def get_by_id(self, id: str) -> Optional[T]:
        """Get entity by ID."""
        pass
    
    @abstractmethod
    async def list_all(self, limit: int = 100, offset: int = 0) -> List[T]:
        """List all entities with pagination."""
        pass
    
    @abstractmethod
    async def save(self, entity: T) -> T:
        """Save or update an entity."""
        pass
    
    @abstractmethod
    async def delete(self, id: str) -> bool:
        """Delete an entity by ID."""
        pass


class UserRepository(ABC):
    """Repository interface for User entities."""
    
    @abstractmethod
    async def get_by_id(self, user_id: str) -> Optional[User]:
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        pass
    
    @abstractmethod
    async def get_by_team(self, team_id: str) -> List[User]:
        pass
    
    @abstractmethod
    async def save(self, user: User) -> User:
        pass
    
    @abstractmethod
    async def delete(self, user_id: str) -> bool:
        pass


class TeamRepository(ABC):
    """Repository interface for Team entities."""
    
    @abstractmethod
    async def get_by_id(self, team_id: str) -> Optional[Team]:
        pass
    
    @abstractmethod
    async def get_by_organization(self, organization_id: str) -> List[Team]:
        pass
    
    @abstractmethod
    async def save(self, team: Team) -> Team:
        pass
    
    @abstractmethod
    async def add_member(self, team_id: str, user_id: str) -> bool:
        pass
    
    @abstractmethod
    async def remove_member(self, team_id: str, user_id: str) -> bool:
        pass


class AgentRepository(ABC):
    """Repository interface for Agent entities."""
    
    @abstractmethod
    async def get_by_id(self, agent_id: str) -> Optional[Agent]:
        pass
    
    @abstractmethod
    async def get_by_type(self, agent_type: str) -> List[Agent]:
        pass
    
    @abstractmethod
    async def get_active_agents(self) -> List[Agent]:
        pass
    
    @abstractmethod
    async def save(self, agent: Agent) -> Agent:
        pass
    
    @abstractmethod
    async def activate(self, agent_id: str) -> bool:
        pass
    
    @abstractmethod
    async def deactivate(self, agent_id: str) -> bool:
        pass


class ConversationRepository(ABC):
    """Repository interface for Conversation entities."""
    
    @abstractmethod
    async def get_by_id(self, conversation_id: str) -> Optional[Conversation]:
        pass
    
    @abstractmethod
    async def get_by_participant(self, participant_id: str) -> List[Conversation]:
        pass
    
    @abstractmethod
    async def get_by_agent(self, agent_id: str) -> List[Conversation]:
        pass
    
    @abstractmethod
    async def save(self, conversation: Conversation) -> Conversation:
        pass
    
    @abstractmethod
    async def add_message(self, conversation_id: str, message) -> bool:
        pass
    
    @abstractmethod
    async def archive(self, conversation_id: str) -> bool:
        pass


class TaskRepository(ABC):
    """Repository interface for Task entities."""
    
    @abstractmethod
    async def get_by_id(self, task_id: str) -> Optional[Task]:
        pass
    
    @abstractmethod
    async def get_by_external_id(self, external_id: str) -> Optional[Task]:
        pass
    
    @abstractmethod
    async def get_by_assignee(self, assignee_id: str) -> List[Task]:
        pass
    
    @abstractmethod
    async def get_by_team(self, team_id: str) -> List[Task]:
        pass
    
    @abstractmethod
    async def save(self, task: Task) -> Task:
        pass
    
    @abstractmethod
    async def update_status(self, task_id: str, status: str) -> bool:
        pass


class MemoryRepository(ABC):
    """Repository interface for Memory entries with vector search capabilities."""
    
    @abstractmethod
    async def get_by_id(self, memory_id: str) -> Optional[MemoryEntry]:
        pass
    
    @abstractmethod
    async def get_by_entity(self, entity_id: str, entity_type: EntityType) -> List[MemoryEntry]:
        pass
    
    @abstractmethod
    async def save(self, memory: MemoryEntry) -> MemoryEntry:
        pass
    
    @abstractmethod
    async def search_similar(
        self, 
        embedding: List[float], 
        entity_type: Optional[EntityType] = None,
        entity_id: Optional[str] = None,
        limit: int = 10
    ) -> List[MemoryEntry]:
        """Search for similar memories using vector similarity."""
        pass
    
    @abstractmethod
    async def delete_expired(self) -> int:
        """Delete expired short-term memories."""
        pass


class EventRepository(ABC):
    """Repository interface for Events."""
    
    @abstractmethod
    async def save(self, event: Event) -> Event:
        pass
    
    @abstractmethod
    async def get_by_correlation_id(self, correlation_id: str) -> List[Event]:
        pass
    
    @abstractmethod
    async def get_by_type(self, event_type: str, limit: int = 100) -> List[Event]:
        pass


class EventPublisher(ABC):
    """Event publisher interface for event-driven communication."""
    
    @abstractmethod
    async def publish(self, event: Event) -> None:
        """Publish an event to the event bus."""
        pass
    
    @abstractmethod
    async def subscribe(self, event_type: str, handler) -> None:
        """Subscribe to events of a specific type."""
        pass
