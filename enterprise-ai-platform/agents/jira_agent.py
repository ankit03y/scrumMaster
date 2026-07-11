"""
Jira Agent - Specialized agent for Jira operations.
Works with the JiraClient to perform actions.
"""
from typing import List, Dict, Any
from uuid import UUID
import re

from agents.base_agent import BaseAgent, AgentResponse, AgentContext
from domain.entities import Conversation
from integrations.jira_client import create_jira_client
from config.settings import settings

class JiraAgent(BaseAgent):
    """
    Agent specialized in Jira operations.
    Can create, update, transition issues, and add comments.
    """
    
    def __init__(self):
        super().__init__(
            agent_id="jira_agent",
            name="Jira Agent",
            description="Manages Jira issues: create, update, transition, comment",
            capabilities=[
                "create_issue",
                "update_issue",
                "add_comment",
                "transition_issue",
                "search_issues",
                "get_issue"
            ]
        )
        self.jira_client = None
    
    def _get_jira_client(self):
        """Lazy initialization of Jira client."""
        if not self.jira_client:
            self.jira_client = create_jira_client(
                base_url=settings.JIRA_URL,
                email=settings.JIRA_EMAIL,
                token=settings.JIRA_API_TOKEN
            )
        return self.jira_client
    
    async def process(self, message: str, conversation: Conversation, context: AgentContext) -> AgentResponse:
        """
        Process a user message and execute Jira operation.
        Uses simple intent detection - in production, use LLM for intent classification.
        """
        try:
            jira = self._get_jira_client()
            
            # Simple keyword-based intent detection (replace with LLM classifier)
            input_lower = message.lower()
            
            if "create" in input_lower and ("issue" in input_lower or "ticket" in input_lower):
                return await self._create_issue(jira, message, context)
            elif "update" in input_lower or "change" in input_lower:
                return await self._update_issue(jira, message, context)
            elif "comment" in input_lower or "add" in input_lower:
                return await self._add_comment(jira, message, context)
            elif "transition" in input_lower or "move" in input_lower:
                return await self._transition_issue(jira, message, context)
            elif "search" in input_lower or "find" in input_lower:
                return await self._search_issues(jira, message, context)
            else:
                # Default: get issue details
                return await self._get_issue(jira, message, context)
                
        except Exception as e:
            return AgentResponse.failure_response(
                message="Error performing Jira operation",
                data={"error": "Internal error occurred"}
            )
    
    async def _get_issue(self, jira, user_input: str, context: AgentContext) -> AgentResponse:
        """Get issue by key."""
        # Extract issue key (simple pattern: PROJECT-123)
        match = re.search(r'[A-Z]+-\d+', user_input)
        if not match:
            return AgentResponse.failure_response(message="Please provide a valid issue key (e.g., PROJ-123)")
        
        issue_key = match.group()
        issue = await jira.get_issue(issue_key)
        
        if issue:
            fields = issue["fields"]
            assignee_name = (fields.get('assignee') or {}).get('displayName', 'Unassigned')
            return AgentResponse.success_response(
                message=f"**{issue_key}**: {fields['summary']}\nStatus: {fields['status']['name']}\nAssignee: {assignee_name}",
                data={"issue": issue}
            )
        else:
            return AgentResponse.failure_response(message=f"Issue {issue_key} not found")
    
    async def _create_issue(self, jira, user_input: str, context: AgentContext) -> AgentResponse:
        """Create new issue."""
        # In production, use LLM to extract parameters
        # For now, use defaults
        project = context.metadata.get("project_key", "PROJ")
        summary = user_input.replace("create issue", "").replace("create ticket", "").strip()
        
        result = await jira.create_issue(
            project_key=project,
            summary=summary,
            issue_type="Task"
        )
        
        if "key" in result:
            return AgentResponse.success_response(
                message=f"Created issue {result['key']}: {summary}",
                data={"issue_key": result["key"], "id": result["id"]}
            )
        else:
            return AgentResponse.failure_response(message=f"Failed to create issue: {result}")
    
    async def _update_issue(self, jira, user_input: str, context: AgentContext) -> AgentResponse:
        """Update issue fields."""
        match = re.search(r'[A-Z]+-\d+', user_input)
        if not match:
            return AgentResponse.failure_response(message="Please provide an issue key")
        
        issue_key = match.group()
        # Simple field extraction (production: use LLM)
        fields_to_update = {}
        if "priority" in user_input.lower():
            fields_to_update["priority"] = {"name": "High"}
        
        if fields_to_update:
            result = await jira.update_issue(issue_key, **fields_to_update)
            return AgentResponse.success_response(message=f"Updated {issue_key}", data=result)
        else:
            return AgentResponse.failure_response(message="No fields specified to update")
    
    async def _add_comment(self, jira, user_input: str, context: AgentContext) -> AgentResponse:
        """Add comment to issue."""
        match = re.search(r'[A-Z]+-\d+', user_input)
        if not match:
            return AgentResponse.failure_response(message="Please provide an issue key")
        
        issue_key = match.group()
        comment = user_input.split(issue_key)[-1].strip()
        
        result = await jira.add_comment(issue_key, comment)
        if "id" in result:
            return AgentResponse.success_response(message=f"Comment added to {issue_key}", data=result)
        else:
            return AgentResponse.failure_response(message="Failed to add comment")
    
    async def _transition_issue(self, jira, user_input: str, context: AgentContext) -> AgentResponse:
        """Transition issue to new status."""
        match = re.search(r'[A-Z]+-\d+', user_input)
        if not match:
            return AgentResponse.failure_response(message="Please provide an issue key")
        
        issue_key = match.group()
        
        # Get available transitions
        transitions = await jira.get_transitions(issue_key)
        
        # Simple transition selection (production: use LLM to match intent)
        transition_id = None
        if "done" in user_input.lower() or "complete" in user_input.lower():
            for t in transitions:
                if "done" in t["name"].lower() or "complete" in t["name"].lower():
                    transition_id = t["id"]
                    break
        
        if transition_id:
            result = await jira.transition_issue(issue_key, transition_id)
            return AgentResponse.success_response(message=f"Transitioned {issue_key}", data=result)
        else:
            return AgentResponse.failure_response(
                message=f"Available transitions: {[t['name'] for t in transitions]}"
            )
    
    async def _search_issues(self, jira, user_input: str, context: AgentContext) -> AgentResponse:
        """Search issues using JQL."""
        # Simple JQL construction (production: use LLM to build complex queries)
        jql = f'assignee = currentUser() AND status != Done ORDER BY updated DESC'
        
        result = await jira.search_issues(jql, max_results=10)
        issues = result.get("issues", [])
        
        if issues:
            summary = "\n".join([
                f"- {i['key']}: {i['fields']['summary']} ({i['fields']['status']['name']})"
                for i in issues[:5]
            ])
            return AgentResponse.success_response(
                message=f"Found {len(issues)} issues:\n{summary}",
                data={"issues": issues}
            )
        else:
            return AgentResponse.success_response(message="No issues found")
    
    def get_capabilities(self) -> List[str]:
        return [
            "Create Jira issues",
            "Update issue fields",
            "Add comments",
            "Transition issues",
            "Search issues with JQL",
            "Get issue details"
        ]
