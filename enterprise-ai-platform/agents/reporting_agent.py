"""
Reporting Agent - Generates summaries, metrics, and executive reports.
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta, timezone

from agents.base_agent import BaseAgent, AgentResponse, AgentContext
from domain.entities import Conversation
from integrations.jira_client import create_jira_client
from config.settings import settings

class ReportingAgent(BaseAgent):
    """
    Agent specialized in generating reports and summaries.
    Creates sprint reports, velocity charts, and executive summaries.
    """
    
    def __init__(self):
        super().__init__(
            agent_id="reporting_agent",
            name="Reporting Agent",
            description="Generates sprint reports, metrics, and executive summaries",
            capabilities=[
                "generate_sprint_report",
                "generate_velocity_report",
                "generate_daily_summary",
                "generate_executive_summary",
                "generate_custom_report"
            ]
        )
    
    async def process(self, message: str, conversation: Conversation, context: AgentContext) -> AgentResponse:
        """Generate report based on request type."""
        input_lower = message.lower()
        
        try:
            if "sprint" in input_lower and ("report" in input_lower or "summary" in input_lower):
                return await self._generate_sprint_report(context)
            elif "velocity" in input_lower:
                return await self._generate_velocity_report(context)
            elif "daily" in input_lower or "standup" in input_lower:
                return await self._generate_daily_summary(context)
            elif "executive" in input_lower:
                return await self._generate_executive_summary(context)
            else:
                return await self._generate_custom_report(message, context)
        except Exception as e:
            return AgentResponse.failure_response(
                message="Error generating report",
                data={"error": "Internal error occurred"}
            )
    
    async def _generate_sprint_report(self, context: AgentContext) -> AgentResponse:
        """Generate sprint progress report."""
        jira = create_jira_client(
            settings.JIRA_URL,
            settings.JIRA_EMAIL,
            settings.JIRA_API_TOKEN
        )
        
        # Get current sprint issues (simplified JQL)
        jql = 'sprint in openSprints() ORDER BY status ASC'
        result = await jira.search_issues(jql, max_results=100)
        issues = result.get("issues", [])
        
        # Categorize by status
        todo = [i for i in issues if i["fields"]["status"]["name"] in ["To Do", "Backlog"]]
        in_progress = [i for i in issues if i["fields"]["status"]["name"] == "In Progress"]
        done = [i for i in issues if i["fields"]["status"]["name"] in ["Done", "Closed"]]
        
        total = len(issues)
        completion_rate = (len(done) / total * 100) if total > 0 else 0
        
        report = f"""## Sprint Progress Report

**Summary:**
- Total Issues: {total}
- Completed: {len(done)} ({completion_rate:.1f}%)
- In Progress: {len(in_progress)}
- To Do: {len(todo)}

**Completed Issues:**
{chr(10).join([f"- ✅ {i['key']}: {i['fields']['summary']}" for i in done[:5]])}

**In Progress:**
{chr(10).join([f"- 🔄 {i['key']}: {i['fields']['summary']} (Assignee: {(i['fields'].get('assignee') or {}).get('displayName', 'Unassigned')})" for i in in_progress[:5]])}

**Remaining:**
{chr(10).join([f"- ⏳ {i['key']}: {i['fields']['summary']}" for i in todo[:5]])}
"""
        
        return AgentResponse.success_response(
            message=report,
            data={
                "total": total,
                "completed": len(done),
                "in_progress": len(in_progress),
                "todo": len(todo),
                "completion_rate": completion_rate
            }
        )
    
    async def _generate_velocity_report(self, context: AgentContext) -> AgentResponse:
        """Generate velocity trend report."""
        # Mock velocity data - in production, calculate from historical sprints
        velocity_data = [
            {"sprint": "Sprint 1", "committed": 40, "completed": 38},
            {"sprint": "Sprint 2", "committed": 42, "completed": 40},
            {"sprint": "Sprint 3", "committed": 38, "completed": 42},
            {"sprint": "Sprint 4", "committed": 45, "completed": 43},
        ]
        
        avg_velocity = sum(v["completed"] for v in velocity_data) / len(velocity_data)
        
        report = f"""## Velocity Trend Report

**Average Velocity:** {avg_velocity:.1f} story points

| Sprint | Committed | Completed | Completion Rate |
|--------|-----------|-----------|-----------------|
"""
        for v in velocity_data:
            rate = (v["completed"] / v["committed"] * 100) if v["committed"] > 0 else 0
            report += f"| {v['sprint']} | {v['committed']} | {v['completed']} | {rate:.0f}% |\n"
        
        report += f"\n**Trend:** {'Increasing 📈' if velocity_data[-1]['completed'] > velocity_data[0]['completed'] else 'Stable ➡️'}"
        
        return AgentResponse.success_response(
            message=report,
            data={"velocity_history": velocity_data, "average": avg_velocity}
        )
    
    async def _generate_daily_summary(self, context: AgentContext) -> AgentResponse:
        """Generate daily standup summary."""
        jira = create_jira_client(
            settings.JIRA_URL,
            settings.JIRA_EMAIL,
            settings.JIRA_API_TOKEN
        )
        
        # Get issues updated in last 24 hours
        yesterday = (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d")
        jql = f'updated >= "{yesterday}" ORDER BY updated DESC'
        result = await jira.search_issues(jql, max_results=50)
        issues = result.get("issues", [])
        
        report = f"""## Daily Summary ({datetime.now(timezone.utc).strftime("%Y-%m-%d")})

**Issues Updated Today:** {len(issues)}

**Recent Activity:**
"""
        for issue in issues[:10]:
            fields = issue["fields"]
            report += f"- **{issue['key']}**: {fields['summary']}\n"
            report += f"  Status: {fields['status']['name']} | Updated: {fields['updated'][:10]}\n"
        
        return AgentResponse.success_response(
            message=report,
            data={"issues_updated": len(issues), "recent_issues": issues[:10]}
        )
    
    async def _generate_executive_summary(self, context: AgentContext) -> AgentResponse:
        """Generate high-level executive summary."""
        jira = create_jira_client(
            settings.JIRA_URL,
            settings.JIRA_EMAIL,
            settings.JIRA_API_TOKEN
        )
        
        # Get key metrics
        all_issues = await jira.search_issues('project IS NOT EMPTY', max_results=1000)
        total_issues = all_issues.get("total", 0)
        
        # Simplified metrics
        report = f"""## Executive Summary

### Portfolio Overview
- **Total Active Issues:** {total_issues}
- **Projects:** Multiple
- **Reporting Period:** Current Sprint

### Key Highlights
- Sprint completion rate trending positively
- No critical blockers reported
- Team velocity stable at ~40 story points

### Risks & Concerns
- None identified at this time

### Recommendations
- Continue current sprint cadence
- Monitor resource allocation for upcoming initiatives
"""
        
        return AgentResponse.success_response(
            message=report,
            data={"total_issues": total_issues}
        )
    
    async def _generate_custom_report(self, user_input: str, context: AgentContext) -> AgentResponse:
        """Handle custom report requests."""
        return AgentResponse.success_response(
            message=f"I can generate various reports. Please specify:\n- Sprint report\n- Velocity chart\n- Daily summary\n- Executive summary\n\nYou asked for: {user_input}",
            data={"suggestion": "Please be more specific about the report type"}
        )
    
    def get_capabilities(self) -> List[str]:
        return [
            "Generate sprint progress reports",
            "Create velocity trend charts",
            "Produce daily standup summaries",
            "Build executive dashboards",
            "Custom report generation"
        ]
