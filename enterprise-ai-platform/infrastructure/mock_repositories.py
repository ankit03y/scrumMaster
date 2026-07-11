"""
Mock repository implementations for development and testing.
These will be replaced with real database implementations in production.
"""
from typing import Dict, List, Optional
from datetime import datetime

from domain.entities import (
    User, Team, Organization, Agent, Conversation,
    Task, MemoryEntry, Event, EntityType, MemoryType,
    ConversationMessage, AgentType
)
from domain.repositories import (
    UserRepository, TeamRepository, AgentRepository,
    ConversationRepository, TaskRepository, MemoryRepository,
    EventRepository, EventPublisher
)


class MockUserRepository(UserRepository):
    """In-memory user repository for development."""
    
    def __init__(self):
        self._users: Dict[str, User] = {}
    
    async def get_by_id(self, user_id: str) -> Optional[User]:
        return self._users.get(user_id)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        for user in self._users.values():
            if user.email == email:
                return user
        return None
    
    async def get_by_team(self, team_id: str) -> List[User]:
        return [u for u in self._users.values() if u.team_id == team_id]
    
    async def save(self, user: User) -> User:
        self._users[user.id] = user
        return user
    
    async def delete(self, user_id: str) -> bool:
        if user_id in self._users:
            del self._users[user_id]
            return True
        return False


class MockTeamRepository(TeamRepository):
    """In-memory team repository for development."""
    
    def __init__(self):
        self._teams: Dict[str, Team] = {}
    
    async def get_by_id(self, team_id: str) -> Optional[Team]:
        return self._teams.get(team_id)
    
    async def get_by_organization(self, organization_id: str) -> List[Team]:
        return [t for t in self._teams.values() if t.organization_id == organization_id]
    
    async def save(self, team: Team) -> Team:
        self._teams[team.id] = team
        return team
    
    async def add_member(self, team_id: str, user_id: str) -> bool:
        team = self._teams.get(team_id)
        if team and user_id not in team.members:
            team.members.append(user_id)
            return True
        return False
    
    async def remove_member(self, team_id: str, user_id: str) -> bool:
        team = self._teams.get(team_id)
        if team and user_id in team.members:
            team.members.remove(user_id)
            return True
        return False


class MockAgentRepository(AgentRepository):
    """In-memory agent repository for development."""
    
    def __init__(self):
        self._agents: Dict[str, Agent] = {}
    
    async def get_by_id(self, agent_id: str) -> Optional[Agent]:
        return self._agents.get(agent_id)
    
    async def get_by_type(self, agent_type: str) -> List[Agent]:
        return [a for a in self._agents.values() if a.agent_type.value == agent_type]
    
    async def get_active_agents(self) -> List[Agent]:
        return [a for a in self._agents.values() if a.is_active]
    
    async def save(self, agent: Agent) -> Agent:
        self._agents[agent.id] = agent
        return agent
    
    async def activate(self, agent_id: str) -> bool:
        agent = self._agents.get(agent_id)
        if agent:
            agent.is_active = True
            return True
        return False
    
    async def deactivate(self, agent_id: str) -> bool:
        agent = self._agents.get(agent_id)
        if agent:
            agent.is_active = False
            return True
        return False


class MockConversationRepository(ConversationRepository):
    """In-memory conversation repository for development."""
    
    def __init__(self):
        self._conversations: Dict[str, Conversation] = {}
    
    async def get_by_id(self, conversation_id: str) -> Optional[Conversation]:
        return self._conversations.get(conversation_id)
    
    async def get_by_participant(self, participant_id: str) -> List[Conversation]:
        return [
            c for c in self._conversations.values() 
            if participant_id in c.participant_ids
        ]
    
    async def get_by_agent(self, agent_id: str) -> List[Conversation]:
        return [c for c in self._conversations.values() if c.agent_id == agent_id]
    
    async def save(self, conversation: Conversation) -> Conversation:
        self._conversations[conversation.id] = conversation
        return conversation
    
    async def add_message(self, conversation_id: str, message: ConversationMessage) -> bool:
        conversation = self._conversations.get(conversation_id)
        if conversation:
            conversation.messages.append(message)
            conversation.updated_at = datetime.utcnow()
            return True
        return False
    
    async def archive(self, conversation_id: str) -> bool:
        conversation = self._conversations.get(conversation_id)
        if conversation:
            conversation.status = "archived"
            return True
        return False


class MockTaskRepository(TaskRepository):
    """In-memory task repository for development."""
    
    def __init__(self):
        self._tasks: Dict[str, Task] = {}
    
    async def get_by_id(self, task_id: str) -> Optional[Task]:
        return self._tasks.get(task_id)
    
    async def get_by_external_id(self, external_id: str) -> Optional[Task]:
        for task in self._tasks.values():
            if task.external_id == external_id:
                return task
        return None
    
    async def get_by_assignee(self, assignee_id: str) -> List[Task]:
        return [t for t in self._tasks.values() if t.assignee_id == assignee_id]
    
    async def get_by_team(self, team_id: str) -> List[Task]:
        return [t for t in self._tasks.values() if t.team_id == team_id]
    
    async def save(self, task: Task) -> Task:
        self._tasks[task.id] = task
        return task
    
    async def update_status(self, task_id: str, status: str) -> bool:
        task = self._tasks.get(task_id)
        if task:
            task.status = status
            return True
        return False


class MockMemoryRepository(MemoryRepository):
    """In-memory memory repository for development."""
    
    def __init__(self):
        self._memories: Dict[str, MemoryEntry] = {}
    
    async def get_by_id(self, memory_id: str) -> Optional[MemoryEntry]:
        return self._memories.get(memory_id)
    
    async def get_by_entity(self, entity_id: str, entity_type: EntityType) -> List[MemoryEntry]:
        return [
            m for m in self._memories.values() 
            if m.entity_id == entity_id and m.entity_type == entity_type
        ]
    
    async def save(self, memory: MemoryEntry) -> MemoryEntry:
        self._memories[memory.id] = memory
        return memory
    
    async def search_similar(
        self,
        embedding: List[float],
        entity_type: Optional[EntityType] = None,
        entity_id: Optional[str] = None,
        limit: int = 10
    ) -> List[MemoryEntry]:
        # Mock implementation - returns all matching memories
        # In production, this would use vector similarity search
        results = list(self._memories.values())
        
        if entity_type:
            results = [m for m in results if m.entity_type == entity_type]
        
        if entity_id:
            results = [m for m in results if m.entity_id == entity_id]
        
        return results[:limit]
    
    async def delete_expired(self) -> int:
        now = datetime.utcnow()
        expired = [
            m.id for m in self._memories.values()
            if m.expires_at and m.expires_at < now
        ]
        
        for memory_id in expired:
            del self._memories[memory_id]
        
        return len(expired)


class MockEventRepository(EventRepository):
    """In-memory event repository for development."""
    
    def __init__(self):
        self._events: List[Event] = []
    
    async def save(self, event: Event) -> Event:
        self._events.append(event)
        return event
    
    async def get_by_correlation_id(self, correlation_id: str) -> List[Event]:
        return [e for e in self._events if e.correlation_id == correlation_id]
    
    async def get_by_type(self, event_type: str, limit: int = 100) -> List[Event]:
        return [e for e in self._events if e.event_type == event_type][:limit]


class MockEventPublisher(EventPublisher):
    """In-memory event publisher for development."""
    
    def __init__(self):
        self._subscribers: Dict[str, List[callable]] = {}
    
    async def publish(self, event: Event) -> None:
        # Simple in-memory publishing
        pass
    
    async def subscribe(self, event_type: str, handler) -> None:
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
