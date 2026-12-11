"""Local Ollama generation from retrieved craft evidence; no AWS or API key."""
import json
import os
import requests
from .bedrock_generation import SYSTEM


class OllamaContextGenerator:
    def __init__(self, model_id=None):
        self.model_id = model_id or os.getenv('OLLAMA_MODEL') or 'qwen2.5:3b'
        self.last_status = 'not_tested'
        self.error_type = None

    def generate(self, question, docs):
        if not docs:
            return None
        evidence = [{'id': i, 'title': str(doc.get('title', '')), 'text': str(doc['content'])[:3000]}
                    for i, doc in enumerate(docs, 1)]
        schema = {'type': 'object', 'properties': {
            'status': {'type': 'string', 'enum': ['answered', 'insufficient']},
            'answer': {'type': 'string'},
            'citations': {'type': 'array', 'items': {'type': 'integer', 'minimum': 1, 'maximum': len(docs)}}},
            'required': ['status', 'answer', 'citations'], 'additionalProperties': False}
        payload = {'model': self.model_id, 'stream': False, 'format': schema,
                   'messages': [{'role': 'system', 'content': SYSTEM + ' Keep the answer concise (at most 180 words).'},
                                {'role': 'user', 'content': json.dumps({'question': question, 'evidence': evidence}, ensure_ascii=False)}],
                   'options': {'temperature': 0.0, 'num_ctx': 8192, 'num_predict': 600}, 'keep_alive': '5m'}
        try:
            # Intentionally loopback-only; do not send research or questions to a remote service.
            with requests.Session() as session:
                session.trust_env = False
                response = session.post('http://127.0.0.1:11434/api/chat', json=payload,
                                        timeout=(5, 180), allow_redirects=False)
                if response.status_code != 200:
                    raise RuntimeError(f'Ollama HTTP {response.status_code}')
                body = response.json()
            if body.get('done') is not True or body.get('done_reason') != 'stop':
                raise ValueError('Incomplete Ollama generation')
            result = json.loads(body['message']['content'])
            if not isinstance(result, dict):
                raise ValueError('Invalid response object')
            answer, citations = result.get('answer'), result.get('citations')
            if result.get('status') == 'insufficient' and citations == []:
                self.last_status, self.error_type = 'reachable_insufficient', None
                return None
            if (result.get('status') != 'answered' or not isinstance(answer, str) or not answer.strip()
                    or not isinstance(citations, list) or not citations
                    or any(type(i) is not int or not 1 <= i <= len(docs) for i in citations)):
                raise ValueError('Invalid answer or citation IDs')
            self.last_status, self.error_type = 'verified_response', None
            return answer.strip(), [docs[i-1] for i in dict.fromkeys(citations)]
        except Exception as exc:
            self.last_status, self.error_type = 'error', type(exc).__name__
            raise

    def health(self):
        return {'status': self.last_status, 'model_id': self.model_id, 'error_type': self.error_type}
