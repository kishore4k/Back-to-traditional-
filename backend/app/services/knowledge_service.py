"""Local, source-grounded retrieval using sparse TF-IDF vectors and relevance gates."""
import json
import os
import re
from pathlib import Path
from functools import lru_cache
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

STOP = set(ENGLISH_STOP_WORDS) | {'craft','traditional','tamil','nadu','tell','know','information','question','used','use','made','make','required','today','first','step','please','explain','about'}
TOPICS = {'materials': {'material','materials','ingredient','ingredients','raw','fabric','wood','metal','thread','threads'}, 'techniques': {'technique','techniques','method','methods','process','manufacturing','steps','weaving','carving','stitch','stitches'}, 'history': {'history','origin','origins','historical','century'}, 'tools': {'tool','tools','equipment','needle'}, 'cultural': {'culture','cultural','significance','meaning','uses'}, 'gi': {'gi','geographical','indication','registration','registered','certificate'}, 'overview': {'overview','introduction','describe'}}

def tokens(text):
    return set(re.findall(r"[a-z0-9]+", str(text).lower())) - STOP

class KnowledgeService:
    def __init__(self, data_dir=None):
        self.data_dir = Path(data_dir or os.getenv('DATA_DIR') or Path(__file__).resolve().parents[3] / 'data').resolve()
        self.references_dir = self.data_dir / 'public' / 'references'
        self.documents_dir = self.data_dir / 'processed' / 'documents'
        self.semantic_index = None
        if os.getenv('LOCAL_EMBEDDING_MODEL'):
            from ..rag.semantic_index import SemanticIndex
            self.semantic_index = SemanticIndex(self)

    @staticmethod
    def _load(path, key):
        return json.loads(path.read_text(encoding='utf-8')).get(key, []) if path.is_file() else []

    def get_all_knowledge(self, craft_id=None):
        if craft_id and not re.fullmatch(r'[a-z0-9_]+', craft_id):
            return []
        paths = [self.references_dir / f'{craft_id}_knowledge.json'] if craft_id else sorted(self.references_dir.glob('*_knowledge.json'))
        records = [d for p in paths for d in self._load(p, 'knowledge_records')]
        return records or self.get_documents(craft_id)

    @lru_cache(maxsize=32)
    def get_documents(self, craft_id=None):
        if craft_id and not re.fullmatch(r'[a-z0-9_]+', craft_id):
            return []
        paths = [self.documents_dir / f'{craft_id}_docs.json'] if craft_id else sorted(self.documents_dir.glob('*_docs.json'))
        # Legacy generic Kalamkari is not in the current catalogue; avoid duplicating it in global search.
        return [d for p in paths if craft_id or p.name != 'kalamkari_docs.json' for d in self._load(p, 'documents') if str(d.get('content','')).strip()]

    @lru_cache(maxsize=32)
    def _index(self, craft_id):
        docs = self.get_documents(craft_id)
        if not docs:
            return docs, None, None
        texts = [f"{d.get('title','')} {d.get('title','')} {d.get('metadata',{}).get('topic','')} {d.get('content','')}" for d in docs]
        vectorizer = TfidfVectorizer(stop_words=sorted(STOP), ngram_range=(1,2), sublinear_tf=True)
        matrix = vectorizer.fit_transform(texts)
        return docs, vectorizer, matrix

    def search_knowledge(self, query, craft_id=None, limit=5):
        return self.search_with_method(query, craft_id, limit)[0]

    def search_with_method(self, query, craft_id=None, limit=5):
        """Return documents and the actual per-request retrieval method."""
        query = query.strip()
        if not query:
            return [], "none"
        if not craft_id:
            # Resolve an explicitly named craft to avoid cross-craft citations.
            index = self.data_dir / 'crafts' / 'crafts_index.json'
            if index.is_file():
                matches = []
                normalized = ' '.join(re.findall(r'[a-z0-9]+', query.lower()))
                for item in self._load(index, 'crafts'):
                    name = item['craft_name'].lower()
                    aliases = [name, name.replace('veena','veenai')]
                    for alias in aliases:
                        if re.search(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', normalized):
                            matches.append((len(alias), item['craft_id']))
                if matches:
                    craft_id = max(matches)[1]
        docs, vectorizer, matrix = self._index(craft_id)
        if not docs:
            return [], "none"
        terms = tokens(query)
        # Explicit topic questions can match a section heading even for short queries.
        topic_matches = {topic for topic, words in TOPICS.items() if terms & words}
        generic_overview = bool(re.fullmatch(r'(?:tell me about|what is|describe) (?:this|the) craft[?.! ]*', query.lower()))
        if generic_overview and craft_id:
            topic_matches.add('overview')
            query = 'overview introduction history origin'
            terms = tokens(query)
        if not terms:
            return [], "none"
        scores = cosine_similarity(vectorizer.transform([query]), matrix).ravel()
        ranked=[]
        for i, doc in enumerate(docs):
            heading = str(doc.get('title','')) + ' ' + str(doc.get('metadata',{}).get('topic',''))
            ht = tokens(heading)
            ct = tokens(doc.get('content',''))
            overlap = terms & (ht | ct)
            topic_hit = any(ht & TOPICS[t] or t in ht for t in topic_matches)
            # Require meaningful shared vocabulary; generic topic words alone must not answer unrelated queries.
            specific = set() if generic_overview else (terms - set().union(*(TOPICS[t] for t in topic_matches)) if topic_matches else terms)
            if specific and not (specific & (ht | ct)):
                continue
            if not overlap and not topic_hit:
                continue
            if len(terms) >= 3 and len(overlap) < 2 and not topic_hit:
                continue
            score=float(scores[i]) + (0.22 if topic_hit else 0) + 0.06*len(terms & ht)
            if score < 0.045:
                continue
            ranked.append((score, i))
        ranked.sort(reverse=True)
        limit = max(1, min(limit, 10))
        candidates = [dict(docs[i], relevance_score=round(score,4)) for score,i in ranked[:max(limit, 20)]]
        if self.semantic_index and candidates:
            try:
                return self.semantic_index.rerank(query, candidates, craft_id, limit), "langchain_faiss"
            except Exception as exc:
                self.semantic_index.status = "error"
                self.semantic_index.error_type = type(exc).__name__
                # Local retrieval remains usable if the optional model/dependencies are unavailable.
                import logging
                logging.getLogger(__name__).warning('Optional dense index unavailable; using TF-IDF')
        return candidates[:limit], "tfidf_cosine" if candidates else "none"
