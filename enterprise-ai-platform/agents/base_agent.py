"""
Base agent class and common utilities for all AI agents.
"""
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any, Callable
from pydantic import BaseModel, Field
from datetime import datetime, timezone
import structlog

from domain.entities import Agent as AgentEntity, Conversation, MemoryEntry, EntityType

logger = structlog.get_logger()


class AgentResponse(BaseModel):
    """Standardized response structure for all agent actions."""
    success: bool = True
    message: str
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    action_required: bool = False
    next_step: Optional[str] = None
    requires_approval: bool = False
    approval_context: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def success_response(cls, message: str, data: Optional[Dict] = None, **kwargs) -> 'AgentResponse':
        return cls(success=True, message=message, data=data, **kwargs)

    @classmethod
    def failure_response(cls, message: str, error: Optional[str] = None, **kwargs) -> 'AgentResponse':
        return cls(success=False, message=message, error=error, **kwargs)

    @classmethod
    def approval_response(cls, message: str, context: Dict[str, Any]) -> 'AgentResponse':
        return cls(
            success=True, 
            message=message, 
            requires_approval=True, 
            approval_context=context
        )


class AgentContext(BaseModel):
    """Context passed to agents during execution."""
    user_id: str
    conversation_id: str  # Required, no default
    team_id: Optional[str] = None
    organization_id: Optional[str] = None
    conversation: Optional[Conversation] = None
    memories: List[MemoryEntry] = []
    conversation_history: List[Any] = []
    metadata: Dict[str, Any] = Field(default_factory=dict)


class BaseAgent(ABC):
    """
    Abstract base class for all AI agents.
    All agents must inherit from this class and implement the process method.
    """
    
    def __init__(
        self,
        agent_id: str,
        name: str,
        description: str,
        capabilities: List[str],
        configuration: Optional[Dict[str, Any]] = None
    ):
        self.agent_id = agent_id
        self.name = name
        self.description = description
        self.capabilities = capabilities
        self.configuration = configuration or {}
        logger.info("agent_initialized", agent_id=agent_id, name=name)
    
    @abstractmethod
    async def process(
        self,
        message: str,
        conversation: Conversation,
        context: AgentContext
    ) -> AgentResponse:
        """
        Process a user message and return a standardized response.
        
        Args:
            message: The user's input message
            conversation: The current conversation object
            context: Additional context including memories and history
            
        Returns:
            AgentResponse object with success status, message, and optional data
        """
        pass
    
    async def execute(self, user_input: str, context: AgentContext) -> AgentResponse:
        """
        Legacy wrapper for backwards compatibility.
        Calls process() with a minimal conversation object.
        This allows agents that only implement execute() to work with the orchestrator.
        """
        # Create a minimal conversation mock if not provided
        if context.conversation is None:
            minimal_conversation = Conversation(
                id=context.conversation_id,
                user_id=context.user_id,
                messages=[],
                metadata={}
            )
        else:
            minimal_conversation = context.conversation
        
        return await self.process(user_input, minimal_conversation, context)
    
    async def on_start(self) -> None:
        """Called when the agent is started/registered."""
        logger.info("agent_started", agent_id=self.agent_id)
    
    async def on_stop(self) -> None:
        """Called when the agent is stopped/unregistered."""
        logger.info("agent_stopped", agent_id=self.agent_id)
    
    def get_entity(self) -> AgentEntity:
        """Get the agent entity representation."""
        from domain.entities import AgentType
        
        # Map string type to enum
        type_mapping = {
            "scrum_master": AgentType.SCRUM_MASTER,
            "knowledge": AgentType.KNOWLEDGE,
            "jira": AgentType.JIRA,
            "reporting": AgentType.REPORTING,
            "devops": AgentType.DEVOPS,
            "code_review": AgentType.CODE_REVIEW,
            "incident_manager": AgentType.INCIDENT_MANAGER,
            "release_manager": AgentType.RELEASE_MANAGER,
        }
        
        agent_type = type_mapping.get(self.configuration.get("type", "knowledge"), 
                                       AgentType.KNOWLEDGE)
        
        return AgentEntity(
            id=self.agent_id,
            name=self.name,
            agent_type=agent_type,
            description=self.description,
            capabilities=self.capabilities,
            configuration=self.configuration,
            is_active=True
        )


class ToolRegistry:
    """
    Registry for tools that agents can use.
    Supports dynamic tool registration and discovery.
    """
    
    def __init__(self):
        self._tools: Dict[str, Dict[str, Any]] = {}
    
    def register_tool(
        self,
        name: str,
        description: str,
        func: callable,
        parameters: Optional[Dict[str, Any]] = None
    ) -> None:
        """Register a tool that agents can use."""
        self._tools[name] = {
            "name": name,
            "description": description,
            "func": func,
            "parameters": parameters or {}
        }
        logger.info("tool_registered", tool_name=name)
    
    def unregister_tool(self, name: str) -> bool:
        """Unregister a tool."""
        if name in self._tools:
            del self._tools[name]
            return True
        return False
    
    def get_tool(self, name: str) -> Optional[Dict[str, Any]]:
        """Get a tool by name."""
        return self._tools.get(name)
    
    def list_tools(self) -> List[Dict[str, Any]]:
        """List all registered tools."""
        return list(self._tools.values())
    
    async def execute_tool(self, name: str, **kwargs) -> Any:
        """Execute a tool with the given parameters."""
        tool = self.get_tool(name)
        if not tool:
            raise ValueError(f"Tool not found: {name}")
        
        logger.info("executing_tool", tool_name=name, params=kwargs)
        
        if asyncio.iscoroutinefunction(tool["func"]):
            return await tool["func"](**kwargs)
        else:
            return tool["func"](**kwargs)
