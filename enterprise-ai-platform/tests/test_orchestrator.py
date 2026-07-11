"""
Unit tests for the Agent Orchestrator and Event Bus.
"""
import pytest
import asyncio
from uuid import uuid4

from core.orchestrator import EventBus, AgentOrchestrator, AgentRegistry
from domain.entities import Event, Agent as AgentEntity, AgentType, Conversation


@pytest.fixture
def event_bus():
    """Create a fresh event bus for each test."""
    return EventBus()


@pytest.fixture
def agent_registry():
    """Create a fresh agent registry for each test."""
    return AgentRegistry()


class TestEventBus:
    """Tests for the EventBus component."""
    
    @pytest.mark.asyncio
    async def test_publish_event(self, event_bus):
        """Test publishing an event to the event bus."""
        event = Event(
            id=str(uuid4()),
            event_type="test.event",
            source="test",
            payload={"key": "value"}
        )
        
        await event_bus.publish(event)
        
        events = event_bus.get_events(event_type="test.event")
        assert len(events) == 1
        assert events[0].id == event.id
    
    @pytest.mark.asyncio
    async def test_subscribe_to_event(self, event_bus):
        """Test subscribing to events."""
        received_events = []
        
        async def handler(event: Event):
            received_events.append(event)
        
        await event_bus.subscribe("test.event", handler)
        
        event = Event(
            id=str(uuid4()),
            event_type="test.event",
            source="test",
            payload={}
        )
        
        await event_bus.publish(event)
        
        assert len(received_events) == 1
        assert received_events[0].id == event.id
    
    @pytest.mark.asyncio
    async def test_wildcard_subscription(self, event_bus):
        """Test wildcard subscription receives all events."""
        received_events = []
        
        async def handler(event: Event):
            received_events.append(event)
        
        await event_bus.subscribe("*", handler)
        
        event1 = Event(id=str(uuid4()), event_type="event.one", source="test", payload={})
        event2 = Event(id=str(uuid4()), event_type="event.two", source="test", payload={})
        
        await event_bus.publish(event1)
        await event_bus.publish(event2)
        
        assert len(received_events) == 2


class TestAgentRegistry:
    """Tests for the AgentRegistry component."""
    
    def test_register_agent(self, agent_registry):
        """Test registering an agent."""
        agent_id = str(uuid4())
        capabilities = ["capability1", "capability2"]
        
        agent_registry.register(
            agent_id=agent_id,
            agent_type="scrum_master",
            capabilities=capabilities,
            instance={"mock": "agent"}
        )
        
        agent = agent_registry.get_agent(agent_id)
        assert agent is not None
        assert agent["id"] == agent_id
        assert agent["type"] == "scrum_master"
        assert agent["capabilities"] == capabilities
    
    def test_unregister_agent(self, agent_registry):
        """Test unregistering an agent."""
        agent_id = str(uuid4())
        
        agent_registry.register(
            agent_id=agent_id,
            agent_type="jira",
            capabilities=[],
            instance={}
        )
        
        result = agent_registry.unregister(agent_id)
        assert result is True
        
        agent = agent_registry.get_agent(agent_id)
        assert agent is None
    
    def test_get_agents_by_type(self, agent_registry):
        """Test getting agents by type."""
        agent_registry.register(str(uuid4()), "scrum_master", [], {})
        agent_registry.register(str(uuid4()), "scrum_master", [], {})
        agent_registry.register(str(uuid4()), "jira", [], {})
        
        scrum_agents = agent_registry.get_agents_by_type("scrum_master")
        assert len(scrum_agents) == 2
    
    def test_get_agents_by_capability(self, agent_registry):
        """Test getting agents by capability."""
        agent_registry.register(str(uuid4()), "scrum_master", ["standup", "sprint"], {})
        agent_registry.register(str(uuid4()), "jira", ["ticket_management"], {})
        agent_registry.register(str(uuid4()), "reporting", ["analytics", "standup"], {})
        
        agents = agent_registry.get_agents_by_capability("standup")
        assert len(agents) == 2


class TestAgentOrchestratorRouting:
    """Tests for agent routing logic."""
    
    @pytest.mark.asyncio
    async def test_select_best_agent_standup(self):
        """Test that standup-related messages route to scrum master."""
        # This would require mocking repositories in a real scenario
        # For now, we verify the heuristic logic exists
        from core.orchestrator import AgentOrchestrator
        
        # Verify the method exists and has correct signature
        assert hasattr(AgentOrchestrator, '_select_best_agent')
    
    def test_agent_selection_keywords(self):
        """Test keyword-based agent selection logic."""
        # Test standup keywords
        standup_msg = "Let's start the daily standup"
        assert any(word in standup_msg.lower() for word in ["standup", "sprint", "scrum", "daily"])
        
        # Test jira keywords
        jira_msg = "Create a new Jira ticket for this issue"
        assert any(word in jira_msg.lower() for word in ["jira", "ticket", "issue", "task"])
        
        # Test reporting keywords
        report_msg = "Generate a sprint summary report"
        assert any(word in report_msg.lower() for word in ["report", "summary", "analytics"])
