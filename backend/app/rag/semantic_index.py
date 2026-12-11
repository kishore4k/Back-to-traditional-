"""LangChain Documents + embeddings + FAISS; never load an untrusted pickle.

The FAISS index reranks candidates that passed lexical relevance checks. Model
weights are downloaded only when a user explicitly sets a Hugging Face model.
"""
import hashlib
import json
import os
import tempfile
from pathlib import Path
from threading import RLock


class SemanticIndex:
    def __init__(self, knowledge, model_name=None):
        self.knowledge = knowledge
        self.model_name = model_name or os.environ['LOCAL_EMBEDDING_MODEL']
        self._embeddings = None
        self._stores = {}
        self._lock = RLock()
        self.status = 'not_initialized'
        self.error_type = None
        self.cache_dir = Path(os.getenv('FAISS_CACHE_DIR') or Path(__file__).resolve().parents[2] / '.rag_cache')

    def embeddings(self):
        from langchain_core.embeddings import Embeddings
        if self._embeddings is None:
            if self.model_name == 'hashing':
                # Deterministic offline smoke-test option, NOT a learned semantic model.
                from sklearn.feature_extraction.text import HashingVectorizer
                class HashEmbeddings(Embeddings):
                    def __init__(self):
                        self.vectorizer = HashingVectorizer(n_features=2048, alternate_sign=False, ngram_range=(1, 2), norm='l2')
                    def embed_documents(self, texts):
                        return self.vectorizer.transform(texts).toarray().tolist()
                    def embed_query(self, text):
                        return self.embed_documents([text])[0]
                self._embeddings = HashEmbeddings()
            else:
                from langchain_huggingface import HuggingFaceEmbeddings
                self._embeddings = HuggingFaceEmbeddings(
                    model_name=self.model_name,
                    model_kwargs={'device': 'cpu', 'trust_remote_code': False},
                    encode_kwargs={'normalize_embeddings': True, 'batch_size': 32},
                )
        return self._embeddings

    def store(self, craft_id=None):
        """One shared index; a separate index only for legacy Kalamkari."""
        from langchain_core.documents import Document
        from langchain_community.vectorstores import FAISS
        import numpy as np
        key = 'kalamkari' if craft_id == 'kalamkari' else None
        with self._lock:
            if key in self._stores:
                return self._stores[key]
            records = self.knowledge.get_documents(key)
            if not records:
                return None
            docs = [Document(page_content=f"{d.get('title','')}\n{d['content']}", metadata={'document_id': d['document_id'], 'craft_id': d.get('craft_id')}) for d in records]
            ids = [d.metadata['document_id'] for d in docs]
            if len(set(ids)) != len(ids):
                raise ValueError('Duplicate document IDs in vector corpus')
            texts = [d.page_content for d in docs]
            fingerprint = hashlib.sha256(json.dumps(['v1', self.model_name, ids, texts], ensure_ascii=False).encode()).hexdigest()
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            path = self.cache_dir / f'{fingerprint}.npy'
            embedder = self.embeddings()
            vectors = None
            if path.is_file():
                try:
                    cached = np.load(path, allow_pickle=False)
                    if cached.ndim == 2 and cached.shape[0] == len(texts) and 0 < cached.shape[1] <= 8192 and np.isfinite(cached).all():
                        vectors = cached.astype('float32', copy=False)
                except (OSError, ValueError, EOFError):
                    pass
            if vectors is None:
                vectors = np.asarray(embedder.embed_documents(texts), dtype='float32')
                if vectors.ndim != 2 or vectors.shape[0] != len(texts) or not np.isfinite(vectors).all():
                    raise ValueError('Invalid embedding matrix')
                # Atomic write; no pickle, no credentials, no executable cache.
                with tempfile.NamedTemporaryFile(dir=self.cache_dir, suffix='.npy', delete=False) as f:
                    temporary = Path(f.name)
                    np.save(f, vectors, allow_pickle=False)
                try:
                    os.replace(temporary, path)
                finally:
                    temporary.unlink(missing_ok=True)
            store = FAISS.from_embeddings(list(zip(texts, vectors.tolist())), embedder,
                metadatas=[d.metadata for d in docs], ids=ids, normalize_L2=True)
            self._stores[key] = (store, len(docs))
            self.status = 'ready'
            self.error_type = None
            return self._stores[key]

    def rerank(self, query, candidates, craft_id, limit):
        with self._lock:
            entry = self.store(craft_id)
            if not entry:
                raise RuntimeError('Empty vector index')
            store, size = entry
            allowed = {d['document_id']: d for d in candidates}
            # The corpus is small (~672 documents), so search the complete index,
            # then intersect with eligible IDs. This never silently drops relevant
            # candidates merely because they were not in the first 30 global hits.
            hits = store.similarity_search_with_score(query, k=size)
            ranked = []
            for hit, distance in hits:
                doc_id = hit.metadata['document_id']
                if doc_id in allowed:
                    ranked.append(dict(allowed.pop(doc_id), vector_distance=float(distance)))
            if allowed or len(ranked) != len(candidates):
                raise RuntimeError('FAISS index and relevance candidates are inconsistent')
            self.status = 'ready'
            self.error_type = None
            return ranked[:limit]

    def health(self):
        return {'status': self.status, 'embedding_model': self.model_name,
                'learned_embeddings': self.model_name != 'hashing',
                'indexed_documents': sum(size for _, size in self._stores.values()),
                'error_type': self.error_type}
