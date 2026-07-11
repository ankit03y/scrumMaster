"""
Core engine components for the Enterprise AI Platform.
Includes orchestration, event bus, and agent management.
"""
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime, timezone
import asyncio
import structlog
from uuid import uuid4

from domain.entities import Agent, Event, Conversation, ConversationMessage, EntityType
from domain.repositories import (
    AgentRepository, ConversationRepository, 
    EventRepository, EventPublisher, MemoryRepository
)
from agents.base_agent import AgentContext

logger = structlog.get_logger()


class EventBus:
    """
    In-memory event bus for event-driven communication.
    In production, this would be backed by Redis Pub/Sub or Kafka.
    """
    
    def __init__(self, max_events: int = 10000):
        self._subscribers: Dict[str, List[Callable]] = {}
        self._event_store: List[Event] = []
        self._max_events = max_events
    
    async def publish(self, event: Event) -> None:
        """Publish an event to all subscribers."""
        logger.info("publishing_event", event_type=event.event_type, event_id=event.id)
        
        # Store event with memory leak protection
        self._event_store.append(event)
        if len(self._event_store) > self._max_events:
            # Keep only the last half of events
            self._event_store = self._event_store[-(self._max_events // 2):]
        
        # Notify subscribers - use a copy to avoid mutation issues
        subscribers = list(self._subscribers.get(event.event_type, []))
        subscribers.extend(list(self._subscribers.get("*", [])))  # Wildcard subscribers
        
        tasks = [handler(event) for handler in subscribers]
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            # Log any exceptions instead of swallowing them
            for r in results:
                if isinstance(r, Exception):
                    logger.error("event_handler_failed", error=str(r))
    
    async def subscribe(self, event_type: str, handler: Callable) -> None:
        """Subscribe to events of a specific type."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(handler)
        logger.info("event_subscribed", event_type=event_type)
    
    async def unsubscribe(self, event_type: str, handler: Callable) -> None:
        """Unsubscribe from events."""
        if event_type in self._subscribers and handler in self._subscribers[event_type]:
            self._subscribers[event_type].remove(handler)
            logger.info("event_unsubscribed", event_type=event_type)
    
    def get_events(self, event_type: Optional[str] = None, limit: int = 100) -> List[Event]:
        """Retrieve events from the store."""
        if event_type:
            return [e for e in self._event_store if e.event_type == event_type][-limit:]
        return self._event_store[-limit:]


class AgentOrchestrator:
    """
    Central orchestrator for managing and routing requests to AI agents.
    Implements the coordination layer from the BRD.
    """
    
    def __init__(
        self,
        agent_repository: AgentRepository,
        conversation_repository: ConversationRepository,
        memory_repository: MemoryRepository,
        event_bus: EventBus
    ):
        self.agent_repository = agent_repository
        self.conversation_repository = conversation_repository
        self.memory_repository = memory_repository
        self.event_bus = event_bus
        self._agent_instances: Dict[str, Any] = {}
    
    async def register_agent(self, agent: Agent, instance: Any) -> None:
        """Register an agent instance with the orchestrator."""
        await self.agent_repository.save(agent)
        self._agent_instances[agent.id] = instance
        logger.info("agent_registered", agent_id=agent.id, agent_type=agent.agent_type.value)
        
        # Publish registration event
        event = Event(
            id=str(uuid4()),
            event_type="agent.registered",
            source="orchestrator",
            payload={"agent_id": agent.id, "agent_type": agent.agent_type.value}
        )
        await self.event_bus.publish(event)
    
    async def route_request(
        self,
        user_id: str,
        message: str,
        agent_type: Optional[str] = None,
        conversation_id: Optional[str] = None
    ) -> str:
        """
        Route a user request to the appropriate agent.
        Returns the agent's response.
        """
        logger.info("routing_request", user_id=user_id, agent_type=agent_type)
        
        # Determine target agent
        if agent_type:
            agents = await self.agent_repository.get_by_type(agent_type)
            if not agents:
                raise ValueError(f"No agent found for type: {agent_type}")
            target_agent = agents[0]  # Use first available agent of this type
        else:
            # Auto-detect best agent based on message content
            target_agent = await self._select_best_agent(message)
            if not target_agent:
                raise ValueError("No suitable agent found for the request")
        
        # Get or create conversation
        if conversation_id:
            conversation = await self.conversation_repository.get_by_id(conversation_id)
        else:
            conversation = await self._create_conversation(user_id, target_agent.id)
        
        # Add user message to conversation
        user_message = ConversationMessage(
            id=str(uuid4()),
            conversation_id=conversation.id,
            sender_id=user_id,
            sender_type="user",
            content=message
        )
        await self.conversation_repository.add_message(conversation.id, user_message)
        
        # Get agent instance and process request
        agent_instance = self._agent_instances.get(target_agent.id)
        if not agent_instance:
            raise ValueError(f"Agent instance not found: {target_agent.id}")
        
        # Retrieve relevant memories with proper enum type
        memories = await self.memory_repository.get_by_entity(
            user_id, 
            entity_type=EntityType.USER
        )
        
        # Build proper AgentContext instead of raw dict
        context = AgentContext(
            user_id=user_id,
            conversation_id=conversation.id,
            conversation=conversation,
            memories=memories,
            conversation_history=conversation.messages[-10:] if conversation.messages else []
        )
        
        # Process with agent
        response = await agent_instance.process(
            message=message,
            conversation=conversation,
            context=context
        )
        
        # Add agent response to conversation
        agent_message = ConversationMessage(
            id=str(uuid4()),
            conversation_id=conversation.id,
            sender_id=target_agent.id,
            sender_type="agent",
            content=response,
            metadata={"agent_type": target_agent.agent_type.value}
        )
        await self.conversation_repository.add_message(conversation.id, agent_message)
        
        # Publish conversation event
        event = Event(
            id=str(uuid4()),
            event_type="conversation.message_added",
            source="orchestrator",
            payload={
                "conversation_id": conversation.id,
                "message_id": agent_message.id,
                "agent_id": target_agent.id
            }
        )
        await self.event_bus.publish(event)
        
        return response
    
    async def _select_best_agent(self, message: str) -> Optional[Agent]:
        """Select the best agent based on message content."""
        # Simple heuristic - can be enhanced with ML-based routing
        message_lower = message.lower()
        
        agents = await self.agent_repository.get_active_agents()
        
        if not agents:
            logger.warning("no_agents_available")
            return None
        
        # Priority routing based on keywords
        if any(word in message_lower for word in ["standup", "sprint", "scrum", "daily"]):
            scrum_agents = [a for a in agents if a.agent_type.value == "scrum_master"]
            if scrum_agents:
                return scrum_agents[0]
        
        if any(word in message_lower for word in ["jira", "ticket", "issue", "task"]):
            jira_agents = [a for a in agents if a.agent_type.value == "jira"]
            if jira_agents:
                return jira_agents[0]
        
        if any(word in message_lower for word in ["report", "summary", "analytics"]):
            reporting_agents = [a for a in agents if a.agent_type.value == "reporting"]
            if reporting_agents:
                return reporting_agents[0]
        
        # Default to knowledge agent or first available
        knowledge_agents = [a for a in agents if a.agent_type.value == "knowledge"]
        if knowledge_agents:
            return knowledge_agents[0]
        
        return agents[0]
    
    async def _create_conversation(self, user_id: str, agent_id: str) -> Conversation:
        """Create a new conversation."""
        from domain.entities import Conversation
        conversation = Conversation(
            id=str(uuid4()),
            participant_ids=[user_id],
            agent_id=agent_id,
            status="active"
        )
        return await self.conversation_repository.save(conversation)


class AgentRegistry:
    """
    Registry for managing available agents and their capabilities.
    Provides service discovery for agents.
    """
    
    def __init__(self):
        self._agents: Dict[str, Dict[str, Any]] = {}
    
    def register(
        self,
        agent_id: str,
        agent_type: str,
        capabilities: List[str],
        instance: Any
    ) -> None:
        """Register an agent in the registry."""
        self._agents[agent_id] = {
            "id": agent_id,
            "type": agent_type,
            "capabilities": capabilities,
            "instance": instance,
            "registered_at": datetime.utcnow()
        }
    
    def unregister(self, agent_id: str) -> bool:
        """Unregister an agent."""
        if agent_id in self._agents:
            del self._agents[agent_id]
            return True
        return False
    
    def get_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get agent by ID."""
        return self._agents.get(agent_id)
    
    def get_agents_by_type(self, agent_type: str) -> List[Dict[str, Any]]:
        """Get all agents of a specific type."""
        return [a for a in self._agents.values() if a["type"] == agent_type]
    
    def get_agents_by_capability(self, capability: str) -> List[Dict[str, Any]]:
        """Get all agents with a specific capability."""
        return [
            a for a in self._agents.values() 
            if capability in a["capabilities"]
        ]
    
    def list_all(self) -> List[Dict[str, Any]]:
        """List all registered agents."""
        return list(self._agents.values())
