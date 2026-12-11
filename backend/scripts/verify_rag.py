"""Strict verification; local FAISS by default, paid AWS only with --live.
Run from repository root after installing the appropriate requirements.
Never prints credentials, account ID or secret-bearing AWS exceptions.
"""
import argparse
import os
from pathlib import Path
import sys
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[1]/'.env')


def run():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true',help='Authorize test inference calls in your configured AWS account (charges possible).')
    parser.add_argument('--ollama',action='store_true',help='Verify real local Ollama generation; no AWS call.')
    parser.add_argument('--mode',choices=('bedrock_faiss','bedrock_kb'),default='bedrock_faiss')
    parser.add_argument('--embedding-model',default=None,help='Override LOCAL_EMBEDDING_MODEL for this run. Use hashing for offline library smoke test only.')
    args=parser.parse_args()
    if args.live and args.ollama:
        parser.error('--live and --ollama are mutually exclusive')
    os.environ['RAG_MODE']=args.mode if args.live else ('ollama_faiss' if args.ollama else 'local')
    os.environ['LOCAL_EMBEDDING_MODEL']=args.embedding_model or os.getenv('LOCAL_EMBEDDING_MODEL') or 'sentence-transformers/all-MiniLM-L6-v2'
    if args.live and not os.getenv('BEDROCK_MODEL_ID'):
        print('FAIL: set BEDROCK_MODEL_ID in backend/.env');return 1
    if args.live and args.mode=='bedrock_kb' and not os.getenv('BEDROCK_KNOWLEDGE_BASE_ID'):
        print('FAIL: set BEDROCK_KNOWLEDGE_BASE_ID in backend/.env');return 1
    from app.services.knowledge_service import KnowledgeService
    from app.rag.retriever import RAGRetriever
    service=KnowledgeService()
    q='What materials are used in this craft?';cid='thanjavur_doll'
    docs,method=service.search_with_method(q,cid,3)
    if method!='langchain_faiss' or not docs or not all(d.get('craft_id')==cid for d in docs):
        print('FAIL: LangChain/FAISS retrieval not verified; actual method:',method)
        print(json.dumps(service.semantic_index.health(),indent=2)); return 1
    print('PASS: actual LangChain/FAISS retrieval and craft filter')
    print(json.dumps(service.semantic_index.health(),indent=2))
    if args.live:
        import boto3
        from botocore.config import Config
        try:
            boto3.client('sts',region_name=os.getenv('AWS_REGION','us-east-1'),config=Config(connect_timeout=5,read_timeout=10,retries={'total_max_attempts':1})).get_caller_identity()
            print('PASS: AWS identity authenticated (identifiers hidden)')
        except Exception as exc:
            print('FAIL: AWS authentication:',type(exc).__name__);return 1
    retriever=RAGRetriever(service)
    result=retriever.retrieve_and_generate(q,cid)
    expected=('bedrock_faiss' if args.mode=='bedrock_faiss' else 'bedrock_rag') if args.live else ('ollama_faiss' if args.ollama else 'faiss_local')
    if result['method']!=expected or not result['grounded'] or not result['sources']:
        print('FAIL: expected',expected,'but received',result['method']);print(json.dumps(retriever.health_check(),indent=2));return 1
    print('PASS:',expected,'answer with',len(result['sources']),'source(s)')
    print('Answer:',result['answer'][:600])
    rejected=retriever.retrieve_and_generate('What is the weather today?',cid)
    if rejected['grounded'] or rejected['sources']:
        print('FAIL: unrelated question not rejected'); return 1
    print('PASS: unrelated question rejected')
    if not args.live:
        print('AWS NOT TESTED (no paid call). Run --live only after AWS configuration.')
    if os.environ['LOCAL_EMBEDDING_MODEL']=='hashing':
        print('NOTE: hashing verifies FAISS plumbing only, not learned semantic embeddings.')
    return 0

if __name__=='__main__':sys.exit(run())
