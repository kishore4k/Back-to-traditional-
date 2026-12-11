"""Cloud SDK contract tests; no credentials or network. Optional real FAISS integration."""
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from botocore.stub import Stubber
import boto3
from app.rag.bedrock_generation import BedrockContextGenerator, SYSTEM
from app.rag.retriever import RAGRetriever
from app.services.knowledge_service import KnowledgeService

Q = 'What materials are used in this craft?'
CID = 'thanjavur_doll'
DOC = {'document_id':'d1','craft_id':CID,'title':'Materials', 'content':'Plaster of Paris is a documented material.', 'source_name':'Research dossier', 'source_type':'public_reference'}


def stub_response(text):
    return {'output': {'message': {'role':'assistant','content':[{'text':text}]}},
            'stopReason':'end_turn', 'usage':{'inputTokens':120,'outputTokens':30,'totalTokens':150},
            'metrics':{'latencyMs':20}}


class CloudContract(unittest.TestCase):
    def setUp(self):
        self.sdk = boto3.client('bedrock-runtime', region_name='us-east-1', aws_access_key_id='test', aws_secret_access_key='test')
        self.stub = Stubber(self.sdk)
        self.generator = BedrockContextGenerator('amazon.nova-lite-v1:0','us-east-1',client=self.sdk)
        self.params = {'modelId':'amazon.nova-lite-v1:0','system':[{'text':SYSTEM}],
            'messages':[{'role':'user','content':[{'text':json.dumps({'question':Q,'evidence':[{'id':1,'title':'Materials','text':DOC['content']}]},ensure_ascii=False)}]}],
            'inferenceConfig':{'temperature':0.1,'maxTokens':1000}}
        self.stub.activate()
        self.addCleanup(self.stub.deactivate)

    def enqueue(self, data):
        self.stub.add_response('converse',stub_response(json.dumps(data)),self.params)

    def test_valid_converse_sdk_request(self):
        self.enqueue({'status':'answered','answer':'Plaster of Paris.','citations':[1]})
        answer, docs = self.generator.generate(Q,[DOC]); self.assertEqual(answer,'Plaster of Paris.'); self.assertEqual(docs,[DOC]); self.stub.assert_no_pending_responses()

    def test_invalid_citation_rejected(self):
        self.enqueue({'status':'answered','answer':'Invented source','citations':[2]})
        with self.assertRaises(ValueError): self.generator.generate(Q,[DOC])
        self.stub.assert_no_pending_responses()

    def test_model_can_abstain(self):
        self.enqueue({'status':'insufficient','answer':'Not enough evidence','citations':[]})
        self.assertIsNone(self.generator.generate(Q,[DOC])); self.assertEqual(self.generator.last_status,'reachable_insufficient')

    def pipeline(self, docs, method):
        # Explicit fake retrieval for cloud orchestration contract only (NOT a FAISS test).
        knowledge = Mock(); knowledge.search_with_method.return_value=(docs,method); knowledge.semantic_index=None
        with patch.dict(os.environ, {'RAG_MODE':'bedrock_faiss','BEDROCK_MODEL_ID':'amazon.nova-lite-v1:0'}):
            retriever=RAGRetriever(knowledge)
        retriever.generator=self.generator
        return retriever

    def test_combined_path_response_contract(self):
        self.enqueue({'status':'answered','answer':'Plaster of Paris.','citations':[1]})
        r=self.pipeline([DOC],'langchain_faiss'); result=r.retrieve_and_generate(Q,CID)
        self.assertEqual(result['method'],'bedrock_faiss'); self.assertEqual(result['sources'][0]['reference'],'d1'); self.assertTrue(result['grounded']); self.assertTrue(r.health_check()['bedrock_available']); self.stub.assert_no_pending_responses()

    def test_cloud_error_falls_back(self):
        self.stub.add_client_error('converse',service_error_code='AccessDeniedException',service_message='Denied',http_status_code=403,expected_params=self.params)
        r=self.pipeline([DOC],'langchain_faiss'); result=r.retrieve_and_generate(Q,CID)
        self.assertEqual(result['method'],'faiss_local'); self.assertEqual(r.health_check()['bedrock_status']['status'],'error'); self.assertFalse(r.health_check()['bedrock_available']); self.stub.assert_no_pending_responses()

    def test_no_faiss_no_paid_call(self):
        r=self.pipeline([DOC],'tfidf_cosine'); result=r.retrieve_and_generate(Q,CID)
        self.assertEqual(result['method'],'local_fallback'); self.assertEqual(r.health_check()['bedrock_status']['status'],'faiss_unavailable')

    def test_unrelated_no_paid_call(self):
        r=self.pipeline([],'none'); result=r.retrieve_and_generate('What is quantum computing?',None)
        self.assertFalse(result['grounded']); self.assertFalse(result['sources']); self.assertFalse(r.health_check()['bedrock_available'])

    def test_no_aws_call_for_health(self):
        r=self.pipeline([DOC],'langchain_faiss'); self.assertFalse(r.health_check()['bedrock_available']); self.assertEqual(r.health_check()['bedrock_status']['status'],'not_tested')

    def test_real_faiss_failure_label(self):
        with patch.dict(os.environ,{'LOCAL_EMBEDDING_MODEL':''}):
            service=KnowledgeService()
        service.semantic_index=Mock(); service.semantic_index.rerank.side_effect=RuntimeError('Unavailable')
        docs,method=service.search_with_method(Q,CID,3)
        self.assertEqual(method,'tfidf_cosine'); self.assertTrue(docs); self.assertEqual(service.semantic_index.status,'error')


@unittest.skipUnless(all(importlib.util.find_spec(p) for p in ('langchain_core','langchain_community','faiss')), 'Install requirements-faiss.txt for real LangChain/FAISS tests')
class ActualFaiss(unittest.TestCase):
    def test_real_index_retrieval_and_cache(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,{'LOCAL_EMBEDDING_MODEL':'hashing','FAISS_CACHE_DIR':tmp,'RAG_MODE':'local'}):
            service=KnowledgeService(); docs,method=service.search_with_method(Q,CID,3)
            self.assertEqual(method,'langchain_faiss'); self.assertTrue(docs); self.assertTrue(all(d['craft_id']==CID for d in docs)); self.assertTrue(all('vector_distance' in d for d in docs))
            self.assertEqual(service.semantic_index.health()['indexed_documents'],len(service.get_documents()))
            self.assertEqual(len(list(Path(tmp).glob('*.npy'))),1)
            self.assertEqual(service.search_with_method('What is the weather today?',CID),([], 'none'))
            # A fresh service must reuse the saved vectors without re-embedding corpus.
            fresh=KnowledgeService()
            with patch.object(fresh.semantic_index.embeddings(),'embed_documents',side_effect=AssertionError('must not recompute corpus')) as embed:
                # Query path invokes embed_query, which our hashing adapter delegates to embed_documents.
                with patch.object(fresh.semantic_index.embeddings(),'embed_query',return_value=service.semantic_index.embeddings().embed_query(Q)):
                    second,method=fresh.search_with_method(Q,CID,3)
                self.assertEqual(embed.call_count,0)
            self.assertEqual(method,'langchain_faiss'); self.assertEqual([d['document_id'] for d in docs],[d['document_id'] for d in second])

if __name__=='__main__':unittest.main()
