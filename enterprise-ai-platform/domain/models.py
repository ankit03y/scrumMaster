"""
Database Models for Enterprise AI Agent Platform
Supports PostgreSQL with pgvector for vector embeddings.
"""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID, uuid4
import enum

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Enum as SQLEnum, Boolean
from sqlalchemy.dialects.postgresql import UUID as PGUUID, JSONB
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector

Base = declarative_base()

class UserRole(enum.Enum):
    ADMIN = "admin"
    ENGINEER = "engineer"
    SCRUM_MASTER = "scrum_master"
    PRODUCT_OWNER = "product_owner"
    EXECUTIVE = "executive"

class User(Base):
    __tablename__ = "users"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    email = Column(String, unique=True, nullable=False, index=True)
    full_name = Column(String, nullable=False)
    role = Column(SQLEnum(UserRole), default=UserRole.ENGINEER)
    team_id = Column(PGUUID(as_uuid=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    memories = relationship("EmployeeMemory", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user")

class Team(Base):
    __tablename__ = "teams"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    name = Column(String, nullable=False)
    description = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class EmployeeMemory(Base):
    """
    Long-term memory per employee.
    Stores summarized preferences, context, and historical interactions.
    """
    __tablename__ = "employee_memories"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    
    content = Column(Text, nullable=False)
    category = Column(String, default="general")  # 'preference', 'context', 'summary'
    embedding = Column(Vector(1536))  # pgvector for semantic search
    metadata = Column(JSONB, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="memories")

class ConversationSession(Base):
    """Short-term conversation history."""
    __tablename__ = "conversation_sessions"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"))
    agent_type = Column(String, nullable=False)
    messages = Column(JSONB, default=list)
    is_active = Column(Boolean, default=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    last_activity = Column(DateTime(timezone=True), onupdate=func.now())

class AuditLog(Base):
    """Compliance and security logging."""
    __tablename__ = "audit_logs"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id = Column(PGUUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)
    resource = Column(String)
    details = Column(JSONB)
    status = Column(String, default="SUCCESS")
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    user = relationship("User", back_populates="audit_logs")

class KnowledgeDocument(Base):
    """Indexed documents for RAG."""
    __tablename__ = "knowledge_documents"

    id = Column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    source_type = Column(String, nullable=False)  # 'confluence', 'pdf', 'md'
    source_id = Column(String, nullable=False)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    chunk_index = Column(String, nullable=False)
    embedding = Column(Vector(1536))
    metadata = Column(JSONB, default=dict)
    indexed_at = Column(DateTime(timezone=True), server_default=func.now())
