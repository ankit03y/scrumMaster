"""
Jira Integration - Real API connector.
Handles all Jira operations: issues, comments, transitions, etc.
"""
import aiohttp
from typing import List, Dict, Any, Optional
from datetime import datetime

class JiraClient:
    """Async Jira API client."""
    
    def __init__(self, base_url: str, email: str, api_token: str):
        self.base_url = base_url.rstrip('/')
        self.auth = aiohttp.BasicAuth(login=email, password=api_token)
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
    
    async def get_issue(self, issue_key: str) -> Optional[Dict[str, Any]]:
        """Get Jira issue by key."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
        async with aiohttp.ClientSession(auth=self.auth, headers=self.headers) as session:
            async with session.get(url) as response:
                if response.status == 200:
                    return await response.json()
                return None
    
    async def create_issue(self, project_key: str, summary: str, 
                          issue_type: str = "Task", description: str = "",
                          assignee: str = None) -> Dict[str, Any]:
        """Create a new Jira issue."""
        url = f"{self.base_url}/rest/api/3/issue"
        payload = {
            "fields": {
                "project": {"key": project_key},
                "summary": summary,
                "description": description,
                "issuetype": {"name": issue_type}
            }
        }
        if assignee:
            payload["fields"]["assignee"] = {"accountId": assignee}
        
        async with aiohttp.ClientSession(auth=self.auth, headers=self.headers) as session:
            async with session.post(url, json=payload) as response:
                return await response.json()
    
    async def update_issue(self, issue_key: str, **fields) -> Dict[str, Any]:
        """Update existing Jira issue."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
        payload = {"fields": fields}
        
        async with aiohttp.ClientSession(auth=self.auth, headers=self.headers) as session:
            async with session.put(url, json=payload) as response:
                return await response.json()
    
    async def add_comment(self, issue_key: str, comment: str) -> Dict[str, Any]:
        """Add comment to Jira issue."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/comment"
        payload = {"body": {"type": "doc", "content": [
            {"type": "paragraph", "content": [{"type": "text", "text": comment}]}
        ]}}
        
        async with aiohttp.ClientSession(auth=self.auth, headers=self.headers) as session:
            async with session.post(url, json=payload) as response:
                return await response.json()
    
    async def transition_issue(self, issue_key: str, transition_id: str) -> Dict[str, Any]:
        """Transition issue to next status."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        payload = {"transition": {"id": transition_id}}
        
        async with aiohttp.ClientSession(auth=self.auth, headers=self.headers) as session:
            async with session.post(url, json=payload) as response:
                return await response.json()
    
    async def get_transitions(self, issue_key: str) -> List[Dict[str, Any]]:
        """Get available transitions for an issue."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        async with aiohttp.ClientSession(auth=self.auth, headers=self.headers) as session:
            async with session.get(url) as response:
                data = await response.json()
                return data.get("transitions", [])
    
    async def search_issues(self, jql: str, max_results: int = 50) -> Dict[str, Any]:
        """Search issues using JQL."""
        url = f"{self.base_url}/rest/api/3/search"
        params = {"jql": jql, "maxResults": max_results}
        
        async with aiohttp.ClientSession(auth=self.auth, headers=self.headers) as session:
            async with session.get(url, params=params) as response:
                return await response.json()
    
    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get Jira user by email."""
        url = f"{self.base_url}/rest/api/3/user/search"
        params = {"query": email}
        
        async with aiohttp.ClientSession(auth=self.auth, headers=self.headers) as session:
            async with session.get(url, params=params) as response:
                users = await response.json()
                return users[0] if users else None

# Factory function
def create_jira_client(base_url: str, email: str, token: str) -> JiraClient:
    return JiraClient(base_url, email, token)
