# Enterprise AI Agent Platform

A modular, configurable enterprise AI platform hosting multiple AI agents that collaborate through a common orchestration layer.

## 🎯 Vision

Build a platform that:
- Reduces manual project coordination and repetitive engineering work
- Provides personalized AI assistance to every employee
- Integrates seamlessly with enterprise tools (Jira, Confluence, Teams)
- Creates a reusable AI platform instead of single-purpose bots

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                    API Layer                         │
│              (FastAPI + WebSocket)                   │
└─────────────────────────────────────────────────────┘
                          │
┌─────────────────────────────────────────────────────┐
│                 Core Orchestrator                    │
│           (Agent Routing & Management)               │
└─────────────────────────────────────────────────────┘
                          │
┌──────────┬──────────┬──────────┬──────────┬─────────┐
│  Scrum   │ Knowledge│   Jira   │Reporting │  Voice  │
│  Master  │  Agent   │  Agent   │  Agent   │  Agent  │
└──────────┴──────────┴──────────┴──────────┴─────────┘
                          │
┌─────────────────────────────────────────────────────┐
│              Infrastructure Layer                    │
│  PostgreSQL+pgvector │ Redis │ External APIs        │
└─────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.11+ (for local development)

### Using Docker Compose (Recommended)

```bash
# Clone repository
cd enterprise-ai-platform

# Copy environment file
cp .env.example .env

# Start all services
docker-compose up -d

# Access API documentation
open http://localhost:8000/docs
```

### Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Start PostgreSQL and Redis
docker-compose up -d postgres redis

# Run database migrations
python -c "from infrastructure.database import init_db; init_db()"

# Start API server
uvicorn api.main:app --reload

# Access API documentation
open http://localhost:8000/docs
```

## 📦 Available Agents

### 1. Scrum Master Agent
- Conducts daily standups
- Tracks sprint progress
- Identifies blockers
- Updates Jira automatically

### 2. Knowledge Agent
- RAG-powered search across Confluence, docs, MOPs/SOPs
- Semantic search using vector embeddings
- Context-aware responses

### 3. Jira Agent
- Create, update, transition issues
- Add comments
- Search with JQL
- Real-time synchronization

### 4. Reporting Agent
- Sprint progress reports
- Velocity trend charts
- Daily summaries
- Executive dashboards

## 🔧 Configuration

Edit `.env` file to configure:

- **Database**: PostgreSQL connection settings
- **Redis**: Cache and session storage
- **Security**: JWT secrets and tokens
- **LLM**: OpenAI or other provider keys
- **Integrations**: Jira, Confluence, Teams credentials

## 📁 Project Structure

```
enterprise-ai-platform/
├── api/                  # REST & WebSocket APIs
│   ├── main.py          # FastAPI application
│   ├── routes/          # API endpoints
│   └── websocket/       # WebSocket handlers
├── agents/              # AI Agent implementations
│   ├── base_agent.py    # Base agent class
│   ├── scrum_master_agent.py
│   ├── knowledge_agent.py
│   ├── jira_agent.py
│   └── reporting_agent.py
├── core/                # Core business logic
│   └── orchestrator.py  # Agent orchestration
├── domain/              # Domain layer
│   ├── entities.py      # Business entities
│   ├── models.py        # SQLAlchemy models
│   ├── repositories.py  # Repository interfaces
│   └── repositories_impl.py  # Repository implementations
├── infrastructure/      # Infrastructure adapters
│   ├── database.py      # Database configuration
│   ├── redis_adapter.py # Redis client
│   └── auth.py          # Authentication
├── integrations/        # External integrations
│   ├── jira_client.py   # Jira API client
│   └── confluence_client.py  # Confluence API (TODO)
├── config/              # Configuration
│   └── settings.py      # Pydantic settings
├── tests/               # Test suite
├── docker-compose.yml   # Docker services
├── Dockerfile           # Container image
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## 🔐 Security Features

- JWT-based authentication
- Role-based access control (RBAC)
- Audit logging for all actions
- Encrypted communications
- Environment-based secrets

## 📊 Monitoring & Observability

- Structured logging with structlog
- Health check endpoints
- Token usage tracking (ready for integration)
- Performance metrics (ready for integration)

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest tests/test_agents.py
```

## 🛣️ Roadmap

### Phase 1 (Current)
- ✅ Core architecture
- ✅ PostgreSQL + pgvector setup
- ✅ Redis adapter
- ✅ JWT Authentication
- ✅ Scrum Master Agent
- ✅ Knowledge Agent (RAG)
- ✅ Jira Agent
- ✅ Reporting Agent

### Phase 2 (Next)
- [ ] Voice Agent with speaker identification
- [ ] Confluence integration
- [ ] Microsoft Teams bot
- [ ] Email integration
- [ ] Workflow engine
- [ ] Human approval gates

### Phase 3 (Future)
- [ ] DevOps Agent
- [ ] Code Review Agent
- [ ] Architecture Advisor
- [ ] Multi-tenancy support
- [ ] Advanced analytics dashboard

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

Proprietary - Enterprise Use Only

## 📞 Support

For enterprise support, contact: enterprise-ai-support@company.com
