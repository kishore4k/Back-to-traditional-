"""
Craft Knowledge Ingestion Script

Reads real craft research files from data/crafts/ and produces
processed documents for local RAG retrieval.

This script:
1. Reads actual Markdown files from craft folders
2. Extracts metadata from accompanying JSON files
3. Produces chunked documents in the format expected by knowledge_service
4. Preserves source attribution from research
5. Avoids duplication (Markdown is primary, not MD + JSON + PDF as separate docs)
6. Is safe to run repeatedly (overwrites output files cleanly)
7. Reports missing or malformed files
"""

import json
import re
from pathlib import Path
from typing import List, Dict, Optional
import hashlib


class CraftKnowledgeIngester:
    """Ingests craft research files into processable RAG documents"""
    
    def __init__(self, crafts_dir: str = str(Path(__file__).resolve().parents[2] / "data/crafts"), output_dir: str = str(Path(__file__).resolve().parents[2] / "data/processed/documents")):
        self.crafts_dir = Path(crafts_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def load_craft_index(self) -> Dict:
        """Load the crafts index"""
        index_file = self.crafts_dir / "crafts_index.json"
        if not index_file.exists():
            return {"crafts": []}
        
        with open(index_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def find_craft_files(self, craft_dir: Path) -> Dict[str, Optional[Path]]:
        """
        Find markdown and JSON files for a craft.
        
        Prioritizes detailed research files over old placeholders:
        - thanjavur_doll-1.md (23KB) over knowledge.md (6KB)
        - Files must be >1KB for MD, >500 bytes for JSON
        """
        craft_name = craft_dir.name
        
        files = {
            'markdown': None,
            'json': None
        }
        
        # Look for markdown file
        # Priority: {craft_name}.md > {craft_name}-1.md > knowledge.md > any .md file
        md_candidates = [
            craft_dir / f"{craft_name}.md",
            craft_dir / f"{craft_name}-1.md",
            craft_dir / "knowledge.md"
        ]
        
        for md_file in md_candidates:
            if md_file.exists() and md_file.stat().st_size > 1000:  # At least 1KB
                files['markdown'] = md_file
                break
        
        # If not found, look for any .md file in the directory
        if not files['markdown']:
            for md_file in craft_dir.glob("*.md"):
                if md_file.stat().st_size > 1000:
                    files['markdown'] = md_file
                    break
        
        # Look for JSON file
        # Priority: {craft_name}.json > {craft_name}-2.json > knowledge.json > any .json file
        json_candidates = [
            craft_dir / f"{craft_name}.json",
            craft_dir / f"{craft_name}-2.json",
            craft_dir / "knowledge.json"
        ]
        
        for json_file in json_candidates:
            if json_file.exists() and json_file.stat().st_size > 500:  # At least 500 bytes
                files['json'] = json_file
                break
        
        # If not found, look for any .json file in the directory
        if not files['json']:
            for json_file in craft_dir.glob("*.json"):
                if json_file.stat().st_size > 500:
                    files['json'] = json_file
                    break
        
        return files
    
    def extract_sections_from_markdown(self, content: str) -> List[Dict[str, str]]:
        """Extract sections from markdown content"""
        sections = []
        
        # Split by top-level headings (##)
        parts = re.split(r'\n##\s+', content)
        
        # First part may have title
        if parts[0].strip():
            title_match = re.match(r'^#\s+(.+?)(?:\n|$)', parts[0], re.MULTILINE)
            if title_match:
                craft_title = title_match.group(1)
                intro_content = parts[0][title_match.end():].strip()
                if intro_content and len(intro_content) > 100:
                    sections.append({
                        'title': f"{craft_title} - Introduction",
                        'content': intro_content[:2000]  # Limit chunk size
                    })
        
        # Process remaining sections
        for part in parts[1:]:
            lines = part.strip().split('\n', 1)
            if len(lines) >= 2:
                section_title = lines[0].strip()
                section_content = lines[1].strip()
                
                # Clean section title
                section_title = re.sub(r'[#\-_]+', '', section_title).strip()
                
                if section_content and len(section_content) > 100:
                    # Split long sections into chunks
                    if len(section_content) > 2000:
                        # Try to split by subsections (###)
                        subsections = re.split(r'\n###\s+', section_content)
                        if len(subsections) > 1:
                            for i, subsec in enumerate(subsections):
                                sub_lines = subsec.strip().split('\n', 1)
                                if len(sub_lines) >= 2:
                                    sub_title = sub_lines[0].strip()
                                    sub_content = sub_lines[1].strip()
                                    if sub_content and len(sub_content) > 100:
                                        sections.append({
                                            'title': f"{section_title} - {sub_title}",
                                            'content': sub_content[:2000]
                                        })
                                elif i == 0 and len(sub_lines[0]) > 100:
                                    # First subsection without subtitle
                                    sections.append({
                                        'title': section_title,
                                        'content': sub_lines[0][:2000]
                                    })
                        else:
                            # Just chunk by length
                            chunk_size = 1800
                            for i in range(0, len(section_content), chunk_size):
                                chunk = section_content[i:i+chunk_size].strip()
                                if chunk and len(chunk) > 100:
                                    chunk_title = section_title if i == 0 else f"{section_title} (Part {i//chunk_size + 1})"
                                    sections.append({
                                        'title': chunk_title,
                                        'content': chunk
                                    })
                    else:
                        sections.append({
                            'title': section_title,
                            'content': section_content
                        })
        
        return sections
    
    def load_metadata(self, json_file: Path) -> Dict:
        """Load metadata from JSON file"""
        try:
            with open(json_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    
    def create_document_id(self, craft_id: str, index: int) -> str:
        """Create deterministic document ID"""
        return f"DOC_{craft_id.upper()}_{index:03d}"
    
    def ingest_craft(self, craft_id: str, craft_info: Dict) -> Dict:
        """Ingest a single craft's knowledge"""
        craft_dir = self.crafts_dir / craft_info['directory']
        
        result = {
            'craft_id': craft_id,
            'status': 'unknown',
            'documents_created': 0,
            'files_found': {},
            'issues': []
        }
        
        if not craft_dir.exists():
            result['status'] = 'missing_directory'
            result['issues'].append(f"Directory not found: {craft_dir}")
            return result
        
        # Find files
        files = self.find_craft_files(craft_dir)
        result['files_found'] = {
            'markdown': str(files['markdown']) if files['markdown'] else None,
            'json': str(files['json']) if files['json'] else None
        }
        
        if not files['markdown']:
            result['status'] = 'missing_markdown'
            result['issues'].append("No substantial markdown file found")
            return result
        
        # Read markdown
        try:
            with open(files['markdown'], 'r', encoding='utf-8') as f:
                markdown_content = f.read()
        except Exception as e:
            result['status'] = 'read_error'
            result['issues'].append(f"Error reading markdown: {e}")
            return result
        
        # Extract sections
        sections = self.extract_sections_from_markdown(markdown_content)
        
        if not sections:
            result['status'] = 'no_sections'
            result['issues'].append("No processable sections extracted from markdown")
            return result
        
        # Load metadata
        metadata_dict = {}
        if files['json']:
            metadata_dict = self.load_metadata(files['json'])
        
        # Extract location info
        location = metadata_dict.get('location', {})
        if isinstance(location, dict):
            state = location.get('state', craft_info.get('state', 'Tamil Nadu'))
            district = location.get('district', craft_info.get('district', 'Unknown'))
        else:
            state = craft_info.get('state', 'Tamil Nadu')
            district = craft_info.get('district', 'Unknown')
        
        # Create documents
        documents = []
        for i, section in enumerate(sections):
            doc = {
                'document_id': self.create_document_id(craft_id, i + 1),
                'craft_id': craft_id,
                'title': section['title'],
                'content': section['content'],
                'source_type': 'tamil_nadu_craft_research',
                'source_name': f"{craft_info.get('craft_name', craft_id)} Research Dossier",
                'source_url': None,
                'metadata': {
                    'topic': self.infer_topic(section['title']),
                    'state': state,
                    'district': district,
                    'craft_name': craft_info.get('craft_name', craft_id),
                    'category': craft_info.get('category', 'Traditional Craft'),
                    'language': 'English',
                    'section_index': i + 1
                }
            }
            documents.append(doc)
        
        # Write output
        output_file = self.output_dir / f"{craft_id}_docs.json"
        output_data = {
            'documents': documents,
            'metadata': {
                'total_documents': len(documents),
                'craft': craft_id,
                'craft_name': craft_info.get('craft_name', craft_id),
                'purpose': 'RAG-ready knowledge documents',
                'created_at': '2026-10-14',
                'source_markdown': str(files['markdown'].name) if files['markdown'] else None,
                'source_json': str(files['json'].name) if files['json'] else None,
                'notes': 'Generated from real craft research files'
            }
        }
        
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, indent=2, ensure_ascii=False)
            
            result['status'] = 'success'
            result['documents_created'] = len(documents)
            result['output_file'] = str(output_file)
        except Exception as e:
            result['status'] = 'write_error'
            result['issues'].append(f"Error writing output: {e}")
        
        return result
    
    def infer_topic(self, title: str) -> str:
        """Infer topic category from section title"""
        title_lower = title.lower()
        
        if any(word in title_lower for word in ['introduction', 'overview', 'identity', 'gi']):
            return 'overview'
        elif any(word in title_lower for word in ['history', 'origin', 'evolution']):
            return 'history'
        elif any(word in title_lower for word in ['location', 'geography', 'place']):
            return 'location'
        elif any(word in title_lower for word in ['material', 'wood', 'metal', 'fabric', 'dye']):
            return 'materials'
        elif any(word in title_lower for word in ['tool', 'equipment', 'instrument']):
            return 'tools'
        elif any(word in title_lower for word in ['technique', 'process', 'method', 'step']):
            return 'techniques'
        elif any(word in title_lower for word in ['artisan', 'craftspeople', 'practitioner']):
            return 'artisans'
        elif any(word in title_lower for word in ['market', 'economic', 'trade', 'business']):
            return 'market'
        elif any(word in title_lower for word in ['cultural', 'significance', 'tradition']):
            return 'cultural_significance'
        elif any(word in title_lower for word in ['challenge', 'threat', 'issue', 'problem']):
            return 'challenges'
        else:
            return 'general'
    
    def ingest_all(self) -> Dict:
        """Ingest all crafts from index"""
        index = self.load_craft_index()
        
        results = {
            'total_crafts': len(index.get('crafts', [])),
            'successful': 0,
            'failed': 0,
            'missing': 0,
            'crafts': {}
        }
        
        for craft_info in index.get('crafts', []):
            craft_id = craft_info['craft_id']
            print(f"\nProcessing {craft_id}...")
            
            curated = self.output_dir / f"{craft_id}_docs.json"
            if craft_info.get('research_status') == 'introductory':
                detail = self.crafts_dir / craft_info['directory'] / f'{craft_id}.json'
                docs = json.loads(detail.read_text(encoding='utf-8'))['knowledge_records']
                curated.write_text(json.dumps({'documents': docs, 'metadata': {'coverage': 'introductory', 'total_documents': len(docs)}}, ensure_ascii=False, indent=2), encoding='utf-8')
                count = len(docs)
                result = {'status': 'success', 'documents_created': count, 'issues': [], 'files_found': {}}
            else:
                result = self.ingest_craft(craft_id, craft_info)
            results['crafts'][craft_id] = result
            
            if result['status'] == 'success':
                results['successful'] += 1
                print(f"  SUCCESS {result['documents_created']} documents created")
            elif result['status'] in ['missing_directory', 'missing_markdown']:
                results['missing'] += 1
                print(f"  WARNING Missing: {', '.join(result['issues'])}")
            else:
                results['failed'] += 1
                print(f"  ERROR Failed: {', '.join(result['issues'])}")
        
        return results


def main():
    """Run ingestion"""
    print("=" * 60)
    print("CRAFT KNOWLEDGE INGESTION")
    print("=" * 60)
    
    ingester = CraftKnowledgeIngester()
    results = ingester.ingest_all()
    
    print("\n" + "=" * 60)
    print("INGESTION SUMMARY")
    print("=" * 60)
    print(f"Total crafts: {results['total_crafts']}")
    print(f"Successful: {results['successful']}")
    print(f"Missing data: {results['missing']}")
    print(f"Failed: {results['failed']}")
    
    # Detailed report
    print("\n" + "=" * 60)
    print("DETAILED RESULTS")
    print("=" * 60)
    
    for craft_id, result in results['crafts'].items():
        status_symbol = {
            'success': '[OK]',
            'missing_directory': '[MISS]',
            'missing_markdown': '[WARN]',
            'no_sections': '[WARN]',
            'read_error': '[ERR]',
            'write_error': '[ERR]',
            'unknown': '[?]'
        }.get(result['status'], '[?]')
        
        print(f"\n{status_symbol} {craft_id}")
        print(f"  Status: {result['status']}")
        print(f"  Documents: {result['documents_created']}")
        if result.get('files_found', {}).get('markdown'):
            md_file = Path(result['files_found']['markdown'])
            print(f"  Markdown: {md_file.name}")
        if result.get('issues'):
            for issue in result['issues']:
                print(f"  Issue: {issue}")
    
    # Write summary
    summary_file = ingester.output_dir / "_ingestion_summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    
    print(f"\nSummary written to {summary_file}")
    print("=" * 60)
    
    return results


if __name__ == "__main__":
    main()
