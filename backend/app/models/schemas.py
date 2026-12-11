from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class Source(BaseModel):
    """Source information for knowledge"""
    title: str
    source_type: str
    source_name: str
    source_url: Optional[str] = None
    reference: Optional[str] = None


class AskRequest(BaseModel):
    """Request for Ask the Artisan"""
    question: str = Field(..., min_length=1, max_length=1000)
    craft_id: Optional[str] = None
    lesson_id: Optional[str] = None


class AskResponse(BaseModel):
    """Response from Ask the Artisan"""
    answer: str
    sources: List[Source]
    grounded: bool
    craft_id: Optional[str] = None
    method: Optional[str] = None
    retrieval_method: Optional[str] = None


class CraftStyle(BaseModel):
    """Craft style information"""
    name: str
    region: str
    technique: str
    characteristics: str


class CraftSource(BaseModel):
    """Source attribution for craft data"""
    type: str
    name: str
    description: str
    reliability: str


class Craft(BaseModel):
    """Craft information"""
    craft_id: str
    name: str
    name_meaning: Optional[str] = None
    region: str
    category: str
    status: str
    description: str
    introduction: str
    history: Optional[str] = None
    styles: Optional[List[CraftStyle]] = []
    materials: List[str]
    tools: List[str]
    sources: List[CraftSource]
    cultural_significance: Optional[str] = None
    languages: List[str]
    created_at: str
    data_type: str


class Lesson(BaseModel):
    """Lesson information"""
    id: int
    craft_id: str
    title: str
    number: str
    description: str
    content: str
    key_points: List[str]
    materials: Optional[List[str]] = None
    tools: Optional[List[str]] = None
    common_mistake: str
    expert_tip: str
    image: str


class KnowledgeRecord(BaseModel):
    """Knowledge record from database"""
    id: str
    craft_id: str
    craft_name: str
    topic: str
    title: str
    content: str
    source_type: str
    source_name: str
    source_url: Optional[str] = None
    artisan_id: Optional[str] = None
    language: str
    region: str
    materials: Optional[List[str]] = None
    tools: Optional[List[str]] = None
    techniques: Optional[List[str]] = None
    step_number: Optional[int] = None
    common_mistake: Optional[str] = None
    expert_tip: Optional[str] = None
    cultural_context: Optional[str] = None
    media_reference: Optional[str] = None
    created_at: str


class Document(BaseModel):
    """Processed document for RAG"""
    document_id: str
    craft_id: str
    title: str
    content: str
    source_type: str
    source_name: str
    source_url: Optional[str] = None
    metadata: dict


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: str
    version: str
