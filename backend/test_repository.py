"""Run from repo root: python -m unittest discover -s backend -p test_repository.py"""
import os
import unittest
from pathlib import Path
import sys
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
os.environ['RAG_MODE']='local'
os.environ['LOCAL_EMBEDDING_MODEL']=''
os.environ['BEDROCK_KNOWLEDGE_BASE_ID']=''
from fastapi.testclient import TestClient
from app.main import app
from app.rag.bedrock_client import BedrockRAGClient
from app.services import KnowledgeService

class RepositoryTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client=TestClient(app)
        cls.crafts=cls.client.get('/api/crafts').json()
    def ask(self,q,cid=None):
        r=self.client.post('/api/ask',json={'question':q,'craft_id':cid});self.assertEqual(r.status_code,200);return r.json()
    def test_health(self):
        self.assertEqual(self.client.get('/api/health').status_code,200)
        self.assertTrue(self.client.get('/api/health/rag').json()['rag_status']['local_fallback_available'])
    def test_catalogue(self):
        self.assertEqual(len(self.crafts),16)
        self.assertEqual(len({c['craft_id'] for c in self.crafts}),16)
    def test_all_details(self):
        for craft in self.crafts:
            cid=craft['craft_id'];r=self.client.get('/api/crafts/'+cid)
            self.assertEqual(r.status_code,200,cid);self.assertEqual(r.json()['craft_id'],cid)
    def test_all_knowledge(self):
        for craft in self.crafts:
            r=self.client.get(f"/api/crafts/{craft['craft_id']}/knowledge");self.assertGreater(r.json()['knowledge_count'],0)
    def test_all_lessons(self):
        for craft in self.crafts:
            r=self.client.get(f"/api/crafts/{craft['craft_id']}/lessons");self.assertEqual(r.status_code,200)
            if craft.get('research_status')!='introductory':self.assertGreater(len(r.json()),0)
    def test_veena_metadata(self):
        self.assertTrue(self.client.get('/api/crafts/thanjavur_veenai').json()['materials'])
    def test_netti_metadata(self):
        self.assertIn('Pith',self.client.get('/api/crafts/thanjavur_netti_works').json()['category'])
    def test_material_question(self):
        j=self.ask('What materials are used in this craft?','thanjavur_doll');self.assertTrue(j['grounded']);self.assertTrue(j['sources']);self.assertIn('Plaster of Paris',j['answer'])
    def test_global_question(self):
        j=self.ask('What is the history of Thanjavur Veena?');self.assertTrue(j['grounded']);self.assertTrue(all('Veena' in s['source_name'] for s in j['sources']))
    def test_toda(self):
        j=self.ask('What materials are used in Toda embroidery?');self.assertTrue(j['grounded']);self.assertTrue(any(s['source_url'] for s in j['sources']))
    def test_kottan(self):
        j=self.ask('Tell me about this craft','chettinad_kottan');self.assertTrue(j['grounded']);self.assertTrue(j['sources'])
    def test_off_topic(self):
        for q,cid in [('What is quantum computing?',None),('What is the weather today?','thanjavur_doll'),('What is the capital of France?','thanjavur_doll')]:
            j=self.ask(q,cid);self.assertFalse(j['grounded']);self.assertEqual(j['sources'],[])
    def test_unknown_craft(self):
        self.assertFalse(self.ask('What materials are used?', 'unknown_craft')['grounded'])
        self.assertEqual(self.client.get('/api/crafts/unknown_craft').status_code,404)
    def test_bad_input(self):
        for q in ['', '   ', 'x'*1001]:self.assertEqual(self.client.post('/api/ask',json={'question':q}).status_code,422)
    def test_cors(self):
        r=self.client.options('/api/ask',headers={'Origin':'http://localhost:5173','Access-Control-Request-Method':'POST'});self.assertEqual(r.headers.get('access-control-allow-origin'),'http://localhost:5173')
        r=self.client.get('/api/health',headers={'Origin':'https://untrusted.invalid'});self.assertNotIn('access-control-allow-origin',r.headers)
    def test_path_traversal(self):
        self.assertEqual(KnowledgeService().get_documents('../foo'),[])
    def test_bedrock_request_shape(self):
        # Mock only the cloud transport; validates craft filter and citations, not real AWS availability.
        with patch('app.rag.bedrock_client.boto3.client') as factory:
            sdk=factory.return_value
            sdk.retrieve_and_generate.return_value={'output':{'text':'Documented answer'},'citations':[{'retrievedReferences':[{'content':{'text':'Documented answer'},'metadata':{'craft_id':'thanjavur_doll','craft_name':'Thanjavur Doll','document_id':'doc1'},'location':{'s3Location':{'uri':'s3://example/doc.txt'}}}]}]}
            service=BedrockRAGClient('test-kb','test-model','us-east-1');result=service.retrieve_and_generate('Materials?','thanjavur_doll');self.assertTrue(result['grounded']);self.assertEqual(result['sources'][0]['reference'],'s3://example/doc.txt')
            cfg=sdk.retrieve_and_generate.call_args.kwargs['retrieveAndGenerateConfiguration']['knowledgeBaseConfiguration'];self.assertEqual(cfg['retrievalConfiguration']['vectorSearchConfiguration']['filter']['equals']['value'],'thanjavur_doll')
if __name__=='__main__': unittest.main()
