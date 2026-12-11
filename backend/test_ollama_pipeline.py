"""Ollama contract tests, mocked HTTP only; no model or cloud needed."""
import json
import os
import unittest
from unittest.mock import Mock, patch
from app.rag.ollama_generation import OllamaContextGenerator
from app.rag.retriever import RAGRetriever

DOC = {'document_id':'d1','craft_id':'thanjavur_doll','title':'Materials','content':'Plaster of Paris is a documented material.'}
Q = 'What materials are used in this craft?'

class OllamaContract(unittest.TestCase):
    def setUp(self):
        self.http = patch('app.rag.ollama_generation.requests.Session').start()
        self.addCleanup(patch.stopall)
        self.post = self.http.return_value.__enter__.return_value.post
        knowledge = Mock(); knowledge.semantic_index = None
        knowledge.search_with_method.return_value = ([DOC], 'langchain_faiss')
        self.knowledge = knowledge
        with patch.dict(os.environ, {'RAG_MODE':'ollama_faiss'}):
            self.r = RAGRetriever(knowledge)
    def response(self, result, reason='stop'):
        self.post.return_value.status_code = 200
        self.post.return_value.json.return_value = {'done':True,'done_reason':reason,'message':{'content':json.dumps(result)}}
    def test_generation_and_sources(self):
        self.response({'status':'answered','answer':'Plaster of Paris.','citations':[1]})
        result=self.r.retrieve_and_generate(Q,'thanjavur_doll')
        self.assertEqual(result['method'],'ollama_faiss'); self.assertEqual(result['sources'][0]['reference'],'d1')
        self.assertEqual(self.post.call_args.args[0],'http://127.0.0.1:11434/api/chat')
        self.assertFalse(self.post.call_args.kwargs['json']['stream']); self.assertFalse(self.r.health_check()['bedrock_configured'])
        self.assertEqual(self.r.health_check()['ollama']['status'],'verified_response')
    def test_invalid_citation_fallback(self):
        self.response({'status':'answered','answer':'Invalid','citations':[2]})
        self.assertEqual(self.r.retrieve_and_generate(Q)['method'],'faiss_local')
        self.assertEqual(self.r.health_check()['ollama']['status'],'error')
    def test_truncated_fallback(self):
        self.response({'status':'answered','answer':'Incomplete','citations':[1]},'length')
        self.assertEqual(self.r.retrieve_and_generate(Q)['method'],'faiss_local')
    def test_abstention(self):
        self.response({'status':'insufficient','answer':'Not enough evidence','citations':[]})
        result=self.r.retrieve_and_generate(Q); self.assertFalse(result['grounded']); self.assertFalse(result['sources'])
    def test_no_evidence_no_generation(self):
        self.knowledge.search_with_method.return_value=([], 'none')
        self.assertFalse(self.r.retrieve_and_generate('Weather?')['grounded']); self.post.assert_not_called()
    def test_faiss_required(self):
        self.knowledge.search_with_method.return_value=([DOC], 'tfidf_cosine')
        self.assertEqual(self.r.retrieve_and_generate(Q)['method'],'local_fallback'); self.post.assert_not_called()
    def test_connection_failure(self):
        self.post.side_effect=ConnectionError('offline')
        self.assertEqual(self.r.retrieve_and_generate(Q)['method'],'faiss_local')

if __name__=='__main__': unittest.main()
