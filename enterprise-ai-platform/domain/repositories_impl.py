"""
Repository implementations for database operations.
Implements the repository pattern for clean architecture.
"""
from typing import List, Optional, Dict, Any
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import text

from domain.models import (
    User, EmployeeMemory, AuditLog, 
    KnowledgeDocument, ConversationSession, Team
)

class UserRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, user_id: UUID) -> Optional[User]:
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_by_email(self, email: str) -> Optional[User]:
        return self.db.query(User).filter(User.email == email).first()
    
    def create(self, email: str, full_name: str, role: str = "engineer") -> User:
        user = User(email=email, full_name=full_name, role=role)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user
    
    def list_all(self) -> List[User]:
        return self.db.query(User).all()

class MemoryRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def add_memory(self, user_id: UUID, content: str, category: str = "general", 
                   embedding: Optional[List[float]] = None) -> EmployeeMemory:
        memory = EmployeeMemory(
            user_id=user_id,
            content=content,
            category=category,
            embedding=embedding
        )
        self.db.add(memory)
        self.db.commit()
        self.db.refresh(memory)
        return memory
    
    def get_user_memories(self, user_id: UUID, limit: int = 50) -> List[EmployeeMemory]:
        return (self.db.query(EmployeeMemory)
                .filter(EmployeeMemory.user_id == user_id)
                .order_by(EmployeeMemory.created_at.desc())
                .limit(limit)
                .all())
    
    def search_memories(self, user_id: UUID, query_embedding: List[float], 
                       limit: int = 5) -> List[EmployeeMemory]:
        """Semantic search using pgvector."""
        # Uses PostgreSQL <-> operator for nearest neighbor search
        stmt = text("""
            SELECT id, user_id, content, category, embedding, metadata, created_at
            FROM employee_memories
            WHERE user_id = :user_id
            ORDER BY embedding <-> :query_embedding
            LIMIT :limit
        """)
        result = self.db.execute(stmt, {
            "user_id": user_id,
            "query_embedding": query_embedding,
            "limit": limit
        })
        # Map results back to EmployeeMemory objects
        memories = []
        for row in result:
            memory = EmployeeMemory(
                id=row[0], user_id=row[1], content=row[2],
                category=row[3], embedding=row[4], metadata=row[5],
                created_at=row[6]
            )
            memories.append(memory)
        return memories
    
    def delete_memory(self, memory_id: UUID) -> bool:
        memory = self.db.query(EmployeeMemory).filter(EmployeeMemory.id == memory_id).first()
        if memory:
            self.db.delete(memory)
            self.db.commit()
            return True
        return False

class AuditLogRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def log_action(self, user_id: Optional[UUID], action: str, resource: str = None,
                   details: Dict[str, Any] = None, status: str = "SUCCESS") -> AuditLog:
        log = AuditLog(
            user_id=user_id,
            action=action,
            resource=resource,
            details=details or {},
            status=status
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log
    
    def get_logs(self, user_id: Optional[UUID] = None, limit: int = 100) -> List[AuditLog]:
        query = self.db.query(AuditLog).order_by(AuditLog.timestamp.desc())
        if user_id:
            query = query.filter(AuditLog.user_id == user_id)
        return query.limit(limit).all()

class KnowledgeRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def add_document(self, source_type: str, source_id: str, title: str,
                    content: str, chunk_index: str = "0",
                    embedding: Optional[List[float]] = None) -> KnowledgeDocument:
        doc = KnowledgeDocument(
            source_type=source_type,
            source_id=source_id,
            title=title,
            content=content,
            chunk_index=chunk_index,
            embedding=embedding
        )
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        return doc
    
    def search_documents(self, query_embedding: List[float], limit: int = 5) -> List[KnowledgeDocument]:
        """Semantic search across all knowledge documents."""
        stmt = text("""
            SELECT id, source_type, source_id, title, content, chunk_index, embedding, metadata, indexed_at
            FROM knowledge_documents
            ORDER BY embedding <-> :query_embedding
            LIMIT :limit
        """)
        result = self.db.execute(stmt, {
            "query_embedding": query_embedding,
            "limit": limit
        })
        docs = []
        for row in result:
            doc = KnowledgeDocument(
                id=row[0], source_type=row[1], source_id=row[2],
                title=row[3], content=row[4], chunk_index=row[5],
                embedding=row[6], metadata=row[7], indexed_at=row[8]
            )
            docs.append(doc)
        return docs
    
    def get_by_source(self, source_type: str, source_id: str) -> Optional[KnowledgeDocument]:
        return (self.db.query(KnowledgeDocument)
                .filter(KnowledgeDocument.source_type == source_type,
                       KnowledgeDocument.source_id == source_id)
                .first())

class TeamRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, name: str, description: str = None) -> Team:
        team = Team(name=name, description=description)
        self.db.add(team)
        self.db.commit()
        self.db.refresh(team)
        return team
    
    def get_by_id(self, team_id: UUID) -> Optional[Team]:
        return self.db.query(Team).filter(Team.id == team_id).first()
    
    def list_all(self) -> List[Team]:
        return self.db.query(Team).all()
