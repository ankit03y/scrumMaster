# Enterprise AI Agent Platform

A modular, configurable Enterprise AI Agent Platform hosting multiple AI agents that collaborate through a common orchestration layer.

## 📋 Business Requirements

This platform implements the requirements defined in `Enterprise_AI_Agent_Platform_BRD.docx`:

### Core Capabilities
- ✅ Multi-agent architecture with orchestrator
- ✅ Voice conversations with speaker identification
- ✅ Per-Employee, Team and Organization memory
- ✅ Multi-tier storage: Short-term (Redis), Long-term (PostgreSQL), Knowledge (Vector DB)
- ✅ RAG across Confluence, Jira, MOPs, SOPs, architecture docs
- ✅ Workflow engine, tool registry, plugin SDK
- ✅ Human approval for sensitive actions
- ✅ Multi-LLM abstraction

### Architecture Principles
- Domain-driven design
- Ports and adapters (hexagonal architecture)
- Configuration over code
- Event-first communication
- Plugin-based integrations
- Stateless services with centralized memory

## 🏗️ Project Structure

```
enterprise-ai-platform/
├── core/                    # Core engine, orchestration, event bus
├── domain/                  # Business logic, entities, value objects
├── agents/                  # Agent implementations (Scrum Master, Jira, etc.)
├── infrastructure/          # Database, cache, external services
├── api/                     # REST/GraphQL APIs, WebSocket handlers
├── integrations/            # Jira, Confluence, Teams, Email adapters
├── config/                  # Configuration files and schemas
├── migrations/              # Database migrations
├── docs/                    # Architecture documentation
├── tests/                   # Test suites
└── docker-compose.yml       # Local development setup
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose
- Make (optional)

### Installation

1. **Clone and setup environment**
```bash
cd enterprise-ai-platform
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Start infrastructure services**
```bash
docker-compose up -d
```

3. **Run migrations**
```bash
alembic upgrade head
```

4. **Start the platform**
```bash
python -m api.main
```

## 📚 Documentation

- [Architecture Overview](docs/architecture.md)
- [Agent Development Guide](docs/agents.md)
- [Integration Guide](docs/integrations.md)
- [API Reference](docs/api.md)

## 🎯 Current Status

### Phase 1: Foundation ✅
- [x] Project structure
- [x] Core infrastructure setup
- [ ] Database models
- [ ] Event bus implementation

### Phase 2: MVP Agent 🚧
- [ ] Scrum Master Agent
- [ ] Jira Integration
- [ ] Basic memory system

### Phase 3: Expansion ⏳
- [ ] Voice interface
- [ ] RAG pipeline
- [ ] Additional agents

## 🔧 Technology Stack

- **Language**: Python 3.11+
- **Framework**: FastAPI
- **Agent Orchestration**: LangGraph
- **Database**: PostgreSQL + pgvector
- **Cache/Queue**: Redis
- **ORM**: SQLModel
- **Documentation**: MkDocs + Mermaid

## 📈 Success Metrics

- >90% automated standups
- >95% correct identity recognition
- Reduction in manual Scrum effort
- Accurate Jira synchronization
- Easy onboarding of new agents

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

Proprietary - Enterprise Use Only
