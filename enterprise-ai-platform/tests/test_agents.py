"""
Unit tests for AI Agent implementations.
"""
import pytest
from uuid import uuid4

from agents.scrum_master_agent import create_scrum_master_agent, ScrumMasterAgent
from agents.base_agent import AgentContext
from domain.entities import Conversation


@pytest.fixture
def sample_conversation():
    """Create a sample conversation for testing."""
    return Conversation(
        id=str(uuid4()),
        participant_ids=["user123"],
        agent_id="agent123",
        status="active"
    )


@pytest.fixture
def sample_context():
    """Create a sample agent context."""
    return AgentContext(
        user_id="user123",
        conversation_id="test-conversation-123",
        memories=[],
        conversation_history=[]
    )


class TestScrumMasterAgent:
    """Tests for the Scrum Master Agent."""
    
    def test_create_scrum_master_agent(self):
        """Test creating a scrum master agent."""
        agent = create_scrum_master_agent()
        
        assert isinstance(agent, ScrumMasterAgent)
        assert agent.name == "Scrum Master Assistant"
        assert "conduct_daily_standup" in agent.capabilities
        assert "track_sprint_progress" in agent.capabilities
    
    @pytest.mark.asyncio
    async def test_process_standup_start(self, sample_conversation, sample_context):
        """Test processing a standup start request."""
        agent = create_scrum_master_agent()
        
        response = await agent.process(
            message="start standup",
            conversation=sample_conversation,
            context=sample_context
        )
        
        assert response is not None
        assert len(response) > 0
        assert "standup" in response.lower() or "ready" in response.lower()
    
    @pytest.mark.asyncio
    async def test_process_yesterday_update(self, sample_conversation, sample_context):
        """Test processing yesterday's update."""
        agent = create_scrum_master_agent()
        
        response = await agent.process(
            message="yesterday I worked on the login feature",
            conversation=sample_conversation,
            context=sample_context
        )
        
        assert response is not None
        assert len(response) > 0
    
    @pytest.mark.asyncio
    async def test_process_today_plan(self, sample_conversation, sample_context):
        """Test processing today's plan."""
        agent = create_scrum_master_agent()
        
        response = await agent.process(
            message="today I will work on the API integration",
            conversation=sample_conversation,
            context=sample_context
        )
        
        assert response is not None
        assert len(response) > 0
    
    @pytest.mark.asyncio
    async def test_process_blockers(self, sample_conversation, sample_context):
        """Test processing blocker reporting."""
        agent = create_scrum_master_agent()
        
        response = await agent.process(
            message="I'm blocked by the database issue",
            conversation=sample_conversation,
            context=sample_context
        )
        
        assert response is not None
        assert len(response) > 0
    
    def test_get_entity(self):
        """Test getting agent entity representation."""
        agent = create_scrum_master_agent()
        entity = agent.get_entity()
        
        assert entity.id == agent.agent_id
        assert entity.name == agent.name
        assert entity.is_active is True
        assert entity.capabilities == agent.capabilities


class TestAgentContext:
    """Tests for AgentContext."""
    
    def test_create_context_minimal(self):
        """Test creating context with minimal fields."""
        context = AgentContext(user_id="user123", conversation_id="test-conv-123")
        
        assert context.user_id == "user123"
        assert context.conversation_id == "test-conv-123"
        assert context.memories == []
        assert context.conversation_history == []
    
    def test_create_context_full(self, sample_conversation):
        """Test creating context with all fields."""
        from domain.entities import MemoryEntry, EntityType, MemoryType
        from uuid import uuid4
        
        memory = MemoryEntry(
            id=str(uuid4()),
            entity_id="user123",
            entity_type=EntityType.USER,
            memory_type=MemoryType.LONG_TERM,
            content="User prefers morning standups"
        )
        
        context = AgentContext(
            user_id="user123",
            conversation_id="test-conv-456",
            conversation=sample_conversation,
            memories=[memory],
            conversation_history=[{"role": "user", "content": "hello"}],
            metadata={"test": True}
        )
        
        assert context.user_id == "user123"
        assert context.conversation_id == "test-conv-456"
        assert context.conversation is not None
        assert len(context.memories) == 1
        assert len(context.conversation_history) == 1
        assert context.metadata["test"] is True
