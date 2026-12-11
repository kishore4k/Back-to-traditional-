from fastapi import APIRouter, HTTPException
from typing import List
from ..models import Craft, Lesson
from ..services import CraftService, KnowledgeService

router = APIRouter(prefix="/api/crafts", tags=["crafts"])

craft_service = CraftService()
knowledge_service = KnowledgeService()


@router.get("")
async def get_crafts():
    """Get all available crafts"""
    crafts = craft_service.get_all_crafts()
    return crafts


@router.get("/{craft_id}")
async def get_craft(craft_id: str):
    """Get craft details by ID"""
    craft = craft_service.get_craft_by_id(craft_id)
    
    if not craft:
        raise HTTPException(status_code=404, detail=f"Craft {craft_id} not found")
    
    return craft


@router.get("/{craft_id}/lessons", response_model=List[Lesson])
async def get_craft_lessons(craft_id: str):
    """Get lessons for a craft"""
    if not craft_service.get_craft_by_id(craft_id):
        raise HTTPException(status_code=404, detail="Craft not found")
    lessons = craft_service.get_craft_lessons(craft_id)
    return lessons


@router.get("/{craft_id}/knowledge")
async def get_craft_knowledge(craft_id: str):
    """Get knowledge records for a craft"""
    if not craft_service.get_craft_by_id(craft_id):
        raise HTTPException(status_code=404, detail="Craft not found")
    knowledge = knowledge_service.get_all_knowledge(craft_id)
    return {
        "craft_id": craft_id,
        "knowledge_count": len(knowledge),
        "knowledge": knowledge
    }
