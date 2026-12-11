from typing import List, Dict, Optional
from .knowledge_service import KnowledgeService
from ..rag.retriever import RAGRetriever


class AIService:
    """
    Service for AI-powered question answering.
    
    Uses RAGRetriever for local TF-IDF, optional FAISS and configured Bedrock.
    """
    
    def __init__(self, knowledge_service: KnowledgeService):
        self.knowledge_service = knowledge_service
        # Initialize RAG retriever with local fallback
        self.retriever = RAGRetriever(local_knowledge_service=knowledge_service)
    
    def ask_question(
        self, 
        question: str, 
        craft_id: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Answer a question using RAG retrieval.
        
        Current implementation (Day 3):
        1. Use RAGRetriever which tries Bedrock first
        2. Falls back to local knowledge if Bedrock unavailable
        3. Returns grounded answer with sources
        
        The retriever automatically handles:
        - Bedrock Knowledge Base retrieval (if configured)
        - Local keyword search (fallback)
        - Source attribution
        - Hallucination control
        """
        
        # Use RAG retriever (Bedrock or local fallback)
        try:
            result = self.retriever.retrieve_and_generate(
                query=question,
                craft_id=craft_id
            )
            return result
            
        except Exception as e:
            # Error handling
            return {
                "answer": "An error occurred while processing your question. Please try again.",
                "sources": [],
                "grounded": False,
                "craft_id": craft_id,
                "method": "error"
            }
    
    def health_check(self) -> Dict[str, any]:
        """Check AI service health including RAG status"""
        return self.retriever.health_check()


# Service initialization will happen in main.py
_knowledge_service = None
_ai_service = None


def get_ai_service() -> AIService:
    """Get AI service singleton"""
    global _ai_service, _knowledge_service
    
    if _ai_service is None:
        if _knowledge_service is None:
            _knowledge_service = KnowledgeService()
        _ai_service = AIService(_knowledge_service)
    
    return _ai_service
