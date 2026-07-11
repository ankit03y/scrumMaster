"""
Jira Integration - Real API connector.
Handles all Jira operations: issues, comments, transitions, etc.
"""
import aiohttp
from typing import List, Dict, Any, Optional
from datetime import datetime

class JiraClient:
    """Async Jira API client with proper session management."""
    
    def __init__(self, base_url: str, email: str, api_token: str):
        self.base_url = base_url.rstrip('/')
        self.auth = aiohttp.BasicAuth(login=email, password=api_token)
        self.headers = {
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create a shared session to avoid resource leaks."""
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(auth=self.auth, headers=self.headers)
        return self._session
    
    async def close(self):
        """Close the session when done."""
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def get_issue(self, issue_key: str) -> Optional[Dict[str, Any]]:
        """Get Jira issue by key."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
        session = await self._get_session()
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
        
        session = await self._get_session()
        async with session.post(url, json=payload) as response:
            return await response.json()
    
    async def update_issue(self, issue_key: str, **fields) -> Dict[str, Any]:
        """Update existing Jira issue. Handles 204 No Content properly."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
        payload = {"fields": fields}
        
        session = await self._get_session()
        async with session.put(url, json=payload) as response:
            # Jira returns 204 No Content for successful updates
            if response.status == 204:
                return {"status": "success", "message": "Issue updated"}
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
        """Transition issue to next status. Handles 204 No Content properly."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        payload = {"transition": {"id": transition_id}}
        
        session = await self._get_session()
        async with session.post(url, json=payload) as response:
            # Jira returns 204 No Content for successful transitions
            if response.status == 204:
                return {"status": "success", "message": "Issue transitioned"}
            return await response.json()
    
    async def get_transitions(self, issue_key: str) -> List[Dict[str, Any]]:
        """Get available transitions for an issue."""
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        session = await self._get_session()
        async with session.get(url) as response:
            data = await response.json()
            return data.get("transitions", [])
    
    async def search_issues(self, jql: str, max_results: int = 50) -> Dict[str, Any]:
        """Search issues using JQL."""
        url = f"{self.base_url}/rest/api/3/search"
        params = {"jql": jql, "maxResults": max_results}
        
        session = await self._get_session()
        async with session.get(url, params=params) as response:
            return await response.json()
    
    async def _request(self, method: str, endpoint: str, json_data: Optional[Dict] = None, params: Optional[Dict] = None) -> Any:
        """Internal request handler with proper error handling and 204 support."""
        session = await self._get_session()
        url = f"{self.base_url}{endpoint}"
        
        try:
            async with session.request(method, url, json=json_data, params=params) as response:
                # Handle 204 No Content (common for PUT/DELETE/Transitions)
                if response.status == 204:
                    return {"status": "success"}
                
                response.raise_for_status()
                
                # Check if response has content before parsing JSON
                content_type = response.headers.get('Content-Type', '')
                if 'application/json' in content_type:
                    return await response.json()
                return await response.text()
        except aiohttp.ClientError as e:
            # Log error but don't leak details to caller
            from core.observability.logger import get_logger
            logger = get_logger(__name__)
            logger.error(f"Jira API error: {type(e).__name__}")
            raise

    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get Jira user by email. Safe handling of empty results."""
        try:
            data = await self._request("GET", "/rest/api/3/user/search", params={"query": email})
            if isinstance(data, list) and len(data) > 0:
                return data[0]
            return None
        except Exception:
            return None

# Factory function
def create_jira_client(base_url: str, email: str, token: str) -> JiraClient:
    return JiraClient(base_url, email, token)
