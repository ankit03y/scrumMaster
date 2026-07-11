"""
Scrum Master Agent - MVP Agent for conducting standups and sprint ceremonies.
Implements the primary use case from the BRD.
"""
from typing import Dict, List, Any, Optional
from datetime import datetime, time
import structlog

from agents.base_agent import BaseAgent, AgentContext
from domain.entities import Conversation, Task, TaskStatus

logger = structlog.get_logger()


class ScrumMasterAgent(BaseAgent):
    """
    AI Scrum Master Agent that conducts daily standups, 
    manages sprint ceremonies, and tracks team progress.
    """
    
    def __init__(self, agent_id: str = "scrum-master-001"):
        super().__init__(
            agent_id=agent_id,
            name="Scrum Master Assistant",
            description="AI agent that facilitates agile ceremonies and helps teams stay on track",
            capabilities=[
                "conduct_daily_standup",
                "track_sprint_progress",
                "identify_blockers",
                "generate_sprint_reports",
                "send_reminders",
                "update_jira_status"
            ],
            configuration={
                "type": "scrum_master",
                "standup_time": "09:30",  # Default standup time
                "timezone": "UTC",
                "reminder_enabled": True,
                "jira_integration": True
            }
        )
        
        self._standup_questions = [
            "What did you work on yesterday?",
            "What will you work on today?",
            "Are there any blockers or impediments?"
        ]
    
    async def process(
        self,
        message: str,
        conversation: Conversation,
        context: AgentContext
    ) -> str:
        """Process user messages related to scrum activities."""
        logger.info("scrum_master_processing", user_id=context.user_id, message_length=len(message))
        
        message_lower = message.lower()
        
        # Intent detection and routing
        if any(word in message_lower for word in ["standup", "daily", "ceremony"]):
            return await self._handle_standup(conversation, context)
        
        elif any(word in message_lower for word in ["sprint", "progress", "velocity"]):
            return await self._handle_sprint_progress(context)
        
        elif any(word in message_lower for word in ["blocker", "impediment", "stuck"]):
            return await self._handle_blockers(conversation, context)
        
        elif any(word in message_lower for word in ["report", "summary", "retrospective"]):
            return await self._handle_sprint_report(context)
        
        elif any(word in message_lower for word in ["task", "ticket", "story"]):
            return await self._handle_task_query(message, context)
        
        else:
            return await self._handle_general_inquiry(message, conversation, context)
    
    async def _handle_standup(self, conversation: Conversation, context: AgentContext) -> str:
        """Conduct or participate in a daily standup."""
        logger.info("handling_standup", user_id=context.user_id)
        
        # Check if this is starting a new standup or continuing
        standup_in_progress = self._is_standup_in_progress(conversation)
        
        if not standup_in_progress:
            # Start new standup
            response = (
                "🏃‍♂️ *Daily Standup Started*\n\n"
                "Let's go through the three questions:\n\n"
            )
            
            # Add first question
            response += f"**1. {self._standup_questions[0]}**\n\n"
            response += "_Please share your update, and I'll ask the next questions._"
            
            # Store standup state in conversation metadata
            conversation.metadata["standup_in_progress"] = True
            conversation.metadata["standup_question_index"] = 0
            conversation.metadata["standup_started_at"] = datetime.utcnow().isoformat()
            
            return response
        else:
            # Continue existing standup
            return await self._continue_standup(conversation, context)
    
    async def _continue_standup(self, conversation: Conversation, context: AgentContext) -> str:
        """Continue an ongoing standup conversation."""
        question_index = conversation.metadata.get("standup_question_index", 0) + 1
        
        if question_index >= len(self._standup_questions):
            # Standup complete
            conversation.metadata["standup_in_progress"] = False
            conversation.metadata["standup_completed_at"] = datetime.utcnow().isoformat()
            
            return (
                "✅ *Standup Complete!*\n\n"
                "Thanks for your update! I've captured your responses.\n\n"
                "If you mentioned any blockers, I'll follow up separately.\n"
                "Have a productive day! 🚀"
            )
        else:
            # Ask next question
            conversation.metadata["standup_question_index"] = question_index
            
            return (
                f"**{question_index + 1}. {self._standup_questions[question_index]}**\n\n"
                "_Please share your update._"
            )
    
    def _is_standup_in_progress(self, conversation: Conversation) -> bool:
        """Check if a standup is currently in progress."""
        return conversation.metadata.get("standup_in_progress", False)
    
    async def _handle_sprint_progress(self, context: AgentContext) -> str:
        """Provide sprint progress information."""
        logger.info("handling_sprint_progress", user_id=context.user_id)
        
        # This would integrate with Jira/task system in production
        response = (
            "📊 *Sprint Progress Overview*\n\n"
            "Here's your current sprint status:\n\n"
            "- **Sprint Duration**: Day 5 of 14\n"
            "- **Tasks Completed**: 8/20 (40%)\n"
            "- **Tasks In Progress**: 5\n"
            "- **Tasks Blocked**: 2\n"
            "- **Estimated Velocity**: 42 points\n\n"
            "⚠️ *Attention*: 2 tasks are blocked and may need assistance.\n\n"
            "Would you like me to:\n"
            "• Show detailed task breakdown?\n"
            "• Identify specific blockers?\n"
            "• Generate a burndown chart?"
        )
        
        return response
    
    async def _handle_blockers(self, conversation: Conversation, context: AgentContext) -> str:
        """Handle blocker identification and resolution."""
        logger.info("handling_blockers", user_id=context.user_id)
        
        response = (
            "🚧 *Blocker Management*\n\n"
            "I can help you identify and resolve blockers. Here's what I found:\n\n"
        )
        
        # Simulated blockers - would come from task system in production
        blockers = [
            {"task": "PROJ-123", "description": "Waiting on API access", "owner": "John D."},
            {"task": "PROJ-145", "description": "Database migration issue", "owner": "Sarah M."}
        ]
        
        if blockers:
            for i, blocker in enumerate(blockers, 1):
                response += (
                    f"{i}. **{blocker['task']}**: {blocker['description']}\n"
                    f"   Owner: {blocker['owner']}\n\n"
                )
            
            response += (
                "💡 *Suggestions*:\n"
                "• I can notify the relevant team members\n"
                "• Escalate to engineering manager\n"
                "• Schedule a quick sync meeting\n\n"
                "How would you like to proceed?"
            )
        else:
            response = "✅ Great news! No blockers detected at the moment.\n\n"
        
        return response
    
    async def _handle_sprint_report(self, context: AgentContext) -> str:
        """Generate sprint reports and summaries."""
        logger.info("generating_sprint_report", user_id=context.user_id)
        
        response = (
            "📈 *Sprint Report Generator*\n\n"
            "I can generate various reports for you:\n\n"
            "1. **Sprint Summary** - Overview of completed work\n"
            "2. **Burndown Chart** - Visual progress tracking\n"
            "3. **Velocity Report** - Team velocity trends\n"
            "4. **Retrospective Input** - Gather insights for retro\n"
            "5. **Stakeholder Update** - Executive-friendly summary\n\n"
            "Which report would you like me to generate?"
        )
        
        return response
    
    async def _handle_task_query(self, message: str, context: AgentContext) -> str:
        """Handle queries about specific tasks or stories."""
        logger.info("handling_task_query", user_id=context.user_id)
        
        # Extract task ID from message (simple pattern matching)
        import re
        task_match = re.search(r'[A-Z]+-\d+', message)
        
        if task_match:
            task_id = task_match.group()
            response = (
                f"📋 *Task: {task_id}*\n\n"
                f"Here's what I know about {task_id}:\n\n"
                f"- **Status**: In Progress\n"
                f"- **Assignee**: Current User\n"
                f"- **Priority**: High\n"
                f"- **Due Date**: 2 days remaining\n\n"
                f"Would you like me to:\n"
                f"• Update the status?\n"
                f"• Add a comment?\n"
                f"• Transition to another state?"
            )
        else:
            response = (
                "📝 *Task Management*\n\n"
                "I can help you with tasks! You can:\n\n"
                "• Ask about a specific task (e.g., 'What's the status of PROJ-123?')\n"
                "• Update task status\n"
                "• Create new tasks\n"
                "• Find tasks by assignee or label\n\n"
                "What would you like to do?"
            )
        
        return response
    
    async def _handle_general_inquiry(
        self, 
        message: str, 
        conversation: Conversation, 
        context: AgentContext
    ) -> str:
        """Handle general inquiries not covered by specific handlers."""
        
        response = (
            "🤖 *Scrum Master Assistant*\n\n"
            "I'm here to help with agile ceremonies and team coordination!\n\n"
            "I can assist you with:\n\n"
            "• 🏃‍♂️ **Daily Standups** - Conduct automated standups\n"
            "• 📊 **Sprint Tracking** - Monitor progress and velocity\n"
            "• 🚧 **Blocker Management** - Identify and resolve impediments\n"
            "• 📈 **Reports** - Generate sprint summaries and retrospectives\n"
            "• 🎫 **Task Management** - Update and track Jira tickets\n\n"
            f"You asked: \"{message}\"\n\n"
            "Could you clarify what you'd like help with?"
        )
        
        return response
    
    async def send_standup_reminder(self, team_id: str) -> str:
        """Send automated standup reminder to team members."""
        logger.info("sending_standup_reminder", team_id=team_id)
        
        reminder_time = self.configuration.get("standup_time", "09:30")
        
        response = (
            f"⏰ *Daily Standup Reminder*\n\n"
            f"It's {reminder_time}! Time for our daily standup.\n\n"
            f"Please share your updates by responding with:\n"
            f"1. What you worked on yesterday\n"
            f"2. What you're working on today\n"
            f"3. Any blockers you're facing\n\n"
            f"Or just say 'start standup' and I'll guide you through it!"
        )
        
        return response


# Factory function for creating the agent
def create_scrum_master_agent(agent_id: str = "scrum-master-001") -> ScrumMasterAgent:
    """Factory function to create a Scrum Master agent instance."""
    return ScrumMasterAgent(agent_id=agent_id)
