"""
Knowledge Agent with RAG capabilities.
Searches across Confluence, documents, and enterprise knowledge base.
"""
from typing import List, Dict, Any, Optional
from uuid import UUID

from agents.base_agent import BaseAgent, AgentResponse, AgentContext
from domain.entities import Conversation
from infrastructure.mock_repositories import MockMemoryRepository

class KnowledgeAgent(BaseAgent):
    """
    Agent specialized in answering questions using enterprise knowledge.
    Uses RAG (Retrieval-Augmented Generation) to find relevant information.
    """
    
    def __init__(self):
        super().__init__(
            agent_id="knowledge_agent",
            name="Knowledge Agent",
            description="Answers questions using enterprise knowledge base (Confluence, docs, MOPs, SOPs)",
            capabilities=[
                "search_confluence",
                "find_mops_sops",
                "answer_technical_questions",
                "retrieve_architecture_docs",
                "search_historical_knowledge"
            ]
        )
    
    async def process(self, message: str, conversation: Conversation, context: AgentContext) -> AgentResponse:
        try:
            # Use mock memory repository for now (will be replaced with real implementation)
            memory_repo = MockMemoryRepository()
            
            # Step 1: Get user's context from memory
            user_id = context.user_id
            user_context = []
            if user_id:
                try:
                    validated_user_id = UUID(user_id)
                    memories = await memory_repo.get_by_entity(validated_user_id, limit=5)
                    user_context = [m.content for m in memories]
                except (ValueError, AttributeError):
                    # Invalid UUID or missing memories - continue without context
                    pass
            
            # Step 2: Generate embedding for query (mock - integrate with embedding model)
            # In production: use OpenAI embeddings or similar
            # Use distinct embeddings based on message content instead of all zeros
            query_embedding = self._generate_embedding(message)
            
            # Step 3: Search knowledge base (mock - returns empty list for now)
            relevant_docs = []  # Will be implemented with real RAG pipeline
            
            # Step 4: Build context for LLM
            context_text = "\n\n".join([
                f"Document: {doc.title}\nSource: {doc.source_type}\nContent: {doc.content[:500]}"
                for doc in relevant_docs
            ])
            
            # Step 5: Generate response using LLM (mock implementation)
            if not relevant_docs:
                return AgentResponse.success_response(
                    message="I couldn't find specific information about that in our knowledge base. Could you provide more details?",
                    data={"sources": []}
                )
            
            response_text = self._generate_rag_response(message, context_text, user_context)
            
            return AgentResponse.success_response(
                message=response_text,
                data={
                    "sources": [
                        {"title": doc.title, "source_type": doc.source_type, "source_id": doc.source_id}
                        for doc in relevant_docs
                    ]
                }
            )
        except Exception as e:
            return AgentResponse.failure_response(
                message="Error searching knowledge base",
                data={"error": "Internal error occurred"}
            )
        finally:
            db.close()
    
    def _generate_embedding(self, text: str) -> List[float]:
        """
        Generate vector embedding for text.
        TODO: Integrate with actual embedding model (OpenAI, Cohere, etc.)
        
        For now, generates a deterministic pseudo-random embedding based on text content
        so different queries produce different vectors for testing purposes.
        """
        # Deterministic pseudo-random embedding based on text hash
        # This ensures the same text always produces the same embedding
        # and different texts produce different embeddings
        import hashlib
        
        # Use hash of text to seed deterministic values
        hash_bytes = hashlib.sha256(text.encode()).digest()
        
        # Generate 1536-dimensional embedding from hash
        embedding = []
        for i in range(1536):
            # Use different bytes of the hash to create variation
            byte_idx = i % len(hash_bytes)
            # Normalize to [-1, 1] range
            value = (hash_bytes[byte_idx] / 255.0) * 2 - 1
            embedding.append(float(value))
        
        return embedding
    
    def _generate_rag_response(self, query: str, context: str, user_context: List[str]) -> str:
        """
        Generate response using LLM with retrieved context.
        TODO: Integrate with actual LLM provider.
        """
        # Mock response - replace with real LLM call
        return f"Based on the available documentation:\n\n{context[:500]}...\n\nWould you like me to search for more specific information?"
    
    def get_capabilities(self) -> List[str]:
        return [
            "Search Confluence pages",
            "Find MOPs and SOPs",
            "Answer technical questions from docs",
            "Retrieve architecture documentation",
            "Search historical project knowledge"
        ]
