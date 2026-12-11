"""Explicit, observable RAG modes with graceful local fallback."""
import logging
import os
from .bedrock_client import BedrockRAGClient
from .bedrock_generation import BedrockContextGenerator
from .ollama_generation import OllamaContextGenerator

logger = logging.getLogger(__name__)
NO_ANSWER = ("I couldn't find enough documented information about this in the Back to Traditional "
             "knowledge base. Please ask about a documented craft, its materials, techniques, or history.")


def sources_for(docs):
    sources = []
    seen = set()
    for doc in docs:
        ref = doc.get('document_id') or doc.get('metadata', {}).get('knowledge_id') or doc.get('title','')
        if ref in seen:
            continue
        seen.add(ref)
        sources.append({'title': doc.get('title',''), 'source_type': doc.get('source_type','public_reference'),
                        'source_name': doc.get('source_name') or 'Craft research dossier',
                        'reference': ref, 'source_url': doc.get('source_url')})
    return sources


class RAGRetriever:
    def __init__(self, local_knowledge_service=None):
        self.local_knowledge_service = local_knowledge_service
        # Explicit configuration; no AWS calls in default mode.
        self.mode = os.getenv('RAG_MODE') or ('bedrock_kb' if os.getenv('BEDROCK_KNOWLEDGE_BASE_ID') and os.getenv('BEDROCK_MODEL_ID') else 'local')
        if self.mode not in {'local', 'ollama_faiss', 'bedrock_faiss', 'bedrock_kb'}:
            raise ValueError('RAG_MODE must be local, ollama_faiss, bedrock_faiss, or bedrock_kb')
        self.bedrock_client = None
        self.generator = None
        self.ollama_generator = OllamaContextGenerator() if self.mode == 'ollama_faiss' else None
        self.use_bedrock = self.mode in {'bedrock_faiss', 'bedrock_kb'}
        self.cloud_status = 'disabled' if not self.use_bedrock else 'not_tested'
        self.cloud_error = None
        try:
            if self.mode == 'bedrock_faiss':
                self.generator = BedrockContextGenerator()
            elif self.mode == 'bedrock_kb':
                self.bedrock_client = BedrockRAGClient()
        except Exception as exc:
            self.cloud_status = 'configuration_error'
            self.cloud_error = type(exc).__name__
            logger.warning('Bedrock configuration unavailable; local retrieval remains available')

    def _docs(self, query, craft_id, limit):
        if self.local_knowledge_service is None:
            return [], 'none'
        return self.local_knowledge_service.search_with_method(query, craft_id, limit)

    def retrieve(self, query, craft_id=None, max_results=5):
        docs, _ = self._docs(query, craft_id, max_results)
        # Retrieve method remains local, consistent with the relevance-gated pipeline.
        return [{'content': d.get('content',''), 'metadata': d.get('metadata',{}),
                 'score': d.get('relevance_score',0.0)} for d in docs]

    def retrieve_and_generate(self, query, craft_id=None):
        docs, retrieval = self._docs(query, craft_id, 3)
        if not docs:
            return {'answer': NO_ANSWER, 'sources': [], 'grounded': False, 'craft_id': craft_id,
                    'method': 'local_fallback', 'retrieval_method': retrieval}
        # Grounding gate first. No generation for clearly unrelated questions.
        if self.ollama_generator and retrieval == 'langchain_faiss':
            try:
                generated = self.ollama_generator.generate(query, docs)
                if generated:
                    answer, cited_docs = generated
                    return {'answer': answer, 'sources': sources_for(cited_docs), 'grounded': True,
                            'craft_id': craft_id, 'method': 'ollama_faiss', 'retrieval_method': retrieval}
                # An explicit model abstention is not a generated answer.
                return {'answer': NO_ANSWER, 'sources': [], 'grounded': False, 'craft_id': craft_id,
                        'method': 'local_fallback', 'retrieval_method': retrieval}
            except Exception as exc:
                logger.warning('Ollama generation failed; returning local evidence (%s)', type(exc).__name__)
        elif self.ollama_generator:
            self.ollama_generator.last_status = 'faiss_unavailable'

        if self.mode == 'bedrock_faiss' and self.generator and retrieval == 'langchain_faiss':
            try:
                generated = self.generator.generate(query, docs)
                self.cloud_status = self.generator.last_status
                self.cloud_error = None
                if generated:
                    answer, cited_docs = generated
                    return {'answer': answer, 'sources': sources_for(cited_docs), 'grounded': True,
                            'craft_id': craft_id, 'method': 'bedrock_faiss', 'retrieval_method': retrieval}
            except Exception as exc:
                self.cloud_status = 'error'
                self.cloud_error = type(exc).__name__
                logger.warning('Bedrock generation failed; using retrieved local evidence (%s)', type(exc).__name__)
        elif self.mode == 'bedrock_faiss' and retrieval != 'langchain_faiss':
            self.cloud_status = 'faiss_unavailable'
        elif self.mode == 'bedrock_kb' and self.bedrock_client:
            try:
                # Infer a craft filter from a single-craft local result if no explicit filter was supplied.
                ids = {d.get('craft_id') for d in docs if d.get('craft_id')}
                filter_id = craft_id or (next(iter(ids)) if len(ids)==1 else None)
                result = self.bedrock_client.retrieve_and_generate(query, craft_filter=filter_id)
                sources = result.get('sources', [])
                if filter_id:
                    sources = [s for s in sources if s.get('craft_id') == filter_id]
                if result.get('grounded') and result.get('answer','').strip() and sources and len(sources)==len(result.get('sources',[])):
                    self.cloud_status = 'verified_response'
                    self.cloud_error = None
                    return {'answer': result['answer'], 'sources': sources, 'grounded': True,
                            'craft_id': craft_id, 'method': 'bedrock_rag', 'retrieval_method': 'bedrock_knowledge_base'}
                self.cloud_status = 'reachable_insufficient'
            except Exception as exc:
                self.cloud_status = 'error'
                self.cloud_error = type(exc).__name__
                logger.warning('Managed Bedrock retrieval failed (%s); using local evidence', type(exc).__name__)
        return {'answer': '\n\n'.join(str(d['content']).strip() for d in docs),
                'sources': sources_for(docs), 'grounded': True, 'craft_id': craft_id,
                'method': 'faiss_local' if retrieval == 'langchain_faiss' else 'local_fallback',
                'retrieval_method': retrieval}

    def health_check(self):
        semantic = getattr(self.local_knowledge_service, 'semantic_index', None)
        # Health is observational and never invokes a paid AWS operation.
        return {'bedrock_available': self.cloud_status == 'verified_response',
                'bedrock_configured': self.generator is not None or self.bedrock_client is not None,
                'bedrock_status': {'status': self.cloud_status, 'error_type': self.cloud_error},
                'rag_mode': self.mode,
                'ollama': self.ollama_generator.health() if self.ollama_generator else {'status':'disabled'},
                'local_fallback_available': self.local_knowledge_service is not None,
                'local_retrieval': 'tfidf_cosine', 'optional_dense_index_requested': semantic is not None,
                'faiss': semantic.health() if semantic else {'status':'disabled'}}
