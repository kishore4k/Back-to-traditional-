import json
import os
import re
from typing import List, Optional
from pathlib import Path


class CraftService:
    """Service for managing craft data"""
    
    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir or os.getenv("DATA_DIR") or Path(__file__).resolve().parents[3] / "data").resolve()
        self.crafts_dir = self.data_dir / "public" / "crafts"
        self.crafts_index_path = self.data_dir / "crafts" / "crafts_index.json"
    
    def get_all_crafts(self) -> List[dict]:
        """Get all available crafts from crafts_index.json"""
        crafts = []
        
        # Read from crafts_index.json
        if self.crafts_index_path.exists():
            with open(self.crafts_index_path, 'r', encoding='utf-8') as f:
                index_data = json.load(f)
                crafts = index_data.get('crafts', [])
        
        # Fallback to legacy kalamkari if index not found
        if not crafts:
            kalamkari_path = self.crafts_dir / "kalamkari.json"
            if kalamkari_path.exists():
                with open(kalamkari_path, 'r', encoding='utf-8') as f:
                    craft = json.load(f)
                    crafts.append(craft)
        
        return crafts
    
    def get_craft_by_id(self, craft_id: str) -> Optional[dict]:
        """Get craft by ID - loads rich data from craft-specific JSON files"""
        if not re.fullmatch(r"[a-z0-9_]+", craft_id):
            return None
        base = next((c for c in self.get_all_crafts() if c.get('craft_id') == craft_id), None)
        if base:
            folder = self.data_dir / "crafts" / base.get('directory', craft_id)
            for path in sorted(folder.glob("*.json")):
                if path.name == "knowledge.json":
                    continue
                try:
                    detail = json.loads(path.read_text(encoding='utf-8'))
                    if detail.get('craft_id', craft_id) in (craft_id, folder.name):
                        merged = {**base, **detail, 'craft_id': craft_id}
                        merged.setdefault('location', {'state': base.get('state'), 'district': base.get('district')})
                        return merged
                except (OSError, ValueError):
                    continue
            return base
        path = self.crafts_dir / f"{craft_id}.json"
        return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else None

    def get_craft_lessons(self, craft_id: str) -> List[dict]:
        """Get lessons for a craft"""
        craft = self.get_craft_by_id(craft_id)
        if craft and craft_id != "kalamkari":
            lessons = []
            for i, step in enumerate(craft.get('manufacturing_steps') or [], 1):
                if not isinstance(step, dict):
                    continue
                content = step.get('detailed_explanation') or step.get('explanation') or step.get('description') or ''
                if not isinstance(content, str) or not content.strip():
                    continue
                title = str(step.get('name') or step.get('title') or f'Step {i}')
                def strings(value):
                    return [str(x) for x in value] if isinstance(value, list) else [str(value)] if value else []
                lessons.append({'id': i, 'craft_id': craft_id, 'title': title, 'number': f'{i:02d}', 'description': title,
                    'content': content, 'key_points': strings(step.get('key_points')), 'materials': strings(step.get('materials')),
                    'tools': strings(step.get('tools')), 'common_mistake': str(step.get('common_mistake') or ''),
                    'expert_tip': str(step.get('expert_tip') or ''), 'image': ''})
            return lessons
        # Legacy Kalamkari learning path
        # This can be expanded with actual lesson data files
        
        if craft_id == "kalamkari":
            return [
                {
                    "id": 1,
                    "craft_id": "kalamkari",
                    "title": "Introduction to Kalamkari",
                    "number": "01",
                    "description": "Understanding the basics of Kalamkari art",
                    "content": "Kalamkari is an ancient Indian art form that combines natural dyes, traditional techniques, and artistic expression to create beautiful textiles.",
                    "key_points": [
                        "Kalamkari means 'pen work' (kalam=pen, kari=work)",
                        "Over 3000 years of history",
                        "Two main styles: Srikalahasti and Machilipatnam",
                        "Uses entirely natural materials"
                    ],
                    "materials": None,
                    "tools": None,
                    "common_mistake": "Many beginners don't realize that Kalamkari is not just about painting - it requires deep knowledge of natural dyes and mordants.",
                    "expert_tip": "Study both the Srikalahasti and Machilipatnam styles to understand the full range of Kalamkari techniques.",
                    "image": "https://images.unsplash.com/photo-1610993615421-1f43c0b19e19?w=800&q=80"
                },
                {
                    "id": 2,
                    "craft_id": "kalamkari",
                    "title": "Materials and Natural Dyes",
                    "number": "02",
                    "description": "Essential materials and natural dyes used in Kalamkari",
                    "content": "Kalamkari exclusively uses natural materials. Understanding these materials and how they work together is fundamental to the craft.",
                    "key_points": [
                        "Cotton or silk fabric as the base",
                        "Harda (myrobalan) as the primary mordant",
                        "Natural dyes: indigo, madder, pomegranate, turmeric",
                        "Milk and other organic compounds for preparation"
                    ],
                    "materials": [
                        "Cotton fabric",
                        "Harda (myrobalan fruit)",
                        "Alum",
                        "Indigo",
                        "Madder root",
                        "Pomegranate rind",
                        "Cow milk or buffalo milk"
                    ],
                    "tools": None,
                    "common_mistake": "Using chemically treated fabric without proper washing can prevent dye absorption.",
                    "expert_tip": "The quality of natural dyes depends on proper harvesting season and storage conditions.",
                    "image": "https://images.unsplash.com/photo-1596783969348-1d8f716c2ed1?w=800&q=80"
                },
                {
                    "id": 3,
                    "craft_id": "kalamkari",
                    "title": "Tools and Kalam",
                    "number": "03",
                    "description": "Traditional tools used in Kalamkari art",
                    "content": "The kalam (pen) is the most important tool in Srikalahasti Kalamkari. Understanding how to make and use it properly is essential.",
                    "key_points": [
                        "Kalam is made from bamboo or date palm",
                        "Felt or wool tip holds the dye",
                        "Wooden blocks for Machilipatnam style",
                        "Large vessels for dyeing"
                    ],
                    "materials": None,
                    "tools": [
                        "Kalam (bamboo pen)",
                        "Wooden blocks (for printing)",
                        "Dyeing vessels",
                        "Wooden planks"
                    ],
                    "common_mistake": "Applying too much pressure with the kalam can damage the fabric or cause uneven dye flow.",
                    "expert_tip": "The kalam should be held at a consistent angle, and the felt tip needs regular maintenance to control dye flow.",
                    "image": "https://images.unsplash.com/photo-1452860606245-08befc0ff44b?w=800&q=80"
                }
            ]
        
        return []
