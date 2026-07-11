# Getting Started with Enterprise AI Platform

## Quick Start Guide

### 1. Prerequisites

- Python 3.11 or higher
- Docker and Docker Compose (for infrastructure)
- pip or uv for package management

### 2. Installation

#### Clone and Setup Environment

```bash
cd enterprise-ai-platform

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your settings
# At minimum, set your LLM API key:
# LLM_API_KEY=your-openai-api-key-here
```

### 3. Start Infrastructure

```bash
# Start PostgreSQL, Redis, and other services
docker-compose up -d

# Verify services are running
docker-compose ps
```

### 4. Run the Platform

```bash
# Start the FastAPI server
python -m api.main

# Or with uvicorn directly:
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### 5. Test the API

#### Health Check
```bash
curl http://localhost:8000/health
```

#### List Available Agents
```bash
curl http://localhost:8000/agents
```

#### Chat with Scrum Master Agent
```bash
curl -X POST "http://localhost:8000/chat/user-123" \
  -H "Content-Type: application/json" \
  -d '{"message": "start standup"}'
```

#### Interactive Standup
```bash
# Start a standup session
curl -X GET "http://localhost:8000/standup/start?user_id=user-123"
```

### 6. API Documentation

FastAPI provides automatic interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project Structure

```
enterprise-ai-platform/
├── core/                    # Core orchestration engine
│   └── orchestrator.py      # Agent routing and coordination
├── domain/                  # Business logic layer
│   ├── entities.py          # Domain entities (User, Agent, etc.)
│   └── repositories.py      # Repository interfaces
├── agents/                  # Agent implementations
│   ├── base_agent.py        # Base agent class
│   └── scrum_master_agent.py # MVP Scrum Master agent
├── infrastructure/          # External adapters
│   └── mock_repositories.py # In-memory repos for dev
├── api/                     # REST API layer
│   └── main.py              # FastAPI application
├── config/                  # Configuration
│   └── settings.py          # Settings management
├── docs/                    # Documentation
│   └── architecture.md      # Architecture overview
├── tests/                   # Test suites
├── docker-compose.yml       # Infrastructure services
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Key Concepts

### Agents
AI agents are the core units of functionality. Each agent:
- Inherits from `BaseAgent`
- Implements specific capabilities
- Can access tools and memories
- Processes user requests asynchronously

### Orchestrator
The central coordination layer that:
- Routes requests to appropriate agents
- Manages conversation context
- Handles multi-agent workflows
- Publishes domain events

### Memory System
Three-tier memory architecture:
- **Short-term**: Recent conversation context (Redis)
- **Long-term**: Persistent user data (PostgreSQL)
- **Knowledge**: Semantic search (Vector DB)

### Events
Event-driven communication for:
- Loose coupling between components
- Audit logging
- Async processing
- Side effects

## Development Workflow

### Adding a New Agent

1. Create new agent class:
```python
# agents/my_agent.py
from agents.base_agent import BaseAgent

class MyAgent(BaseAgent):
    async def process(self, message, conversation, context):
        # Your implementation here
        return "Response"
```

2. Register in `api/main.py`:
```python
from agents.my_agent import MyAgent

my_agent = MyAgent()
await orchestrator.register_agent(my_agent.get_entity(), my_agent)
```

### Running Tests

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest tests/ --cov=.
```

### Database Migrations

```bash
# Generate new migration
alembic revision --autogenerate -m "Description"

# Apply migrations
alembic upgrade head
```

## Troubleshooting

### Common Issues

**Port already in use:**
```bash
# Change port in api/main.py or kill existing process
lsof -ti:8000 | xargs kill
```

**Database connection failed:**
```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# View logs
docker-compose logs postgres
```

**Import errors:**
```bash
# Ensure you're in the project directory
cd enterprise-ai-platform

# Reinstall dependencies
pip install -r requirements.txt
```

## Next Steps

1. **Read the [Architecture Documentation](docs/architecture.md)**
2. **Explore the [API Documentation](http://localhost:8000/docs)**
3. **Customize the Scrum Master Agent** for your team's needs
4. **Add Jira Integration** for real task tracking
5. **Implement additional agents** based on your requirements

## Support

For questions or issues:
- Check the documentation in `/docs`
- Review the BRD: `Enterprise_AI_Agent_Platform_BRD.docx`
- Examine code examples in `/agents` and `/core`

## Contributing

See CONTRIBUTING.md for guidelines on contributing to the platform.
