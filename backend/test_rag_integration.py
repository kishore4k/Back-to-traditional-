"""
RAG Integration Test Script

Tests the RAG retriever with both local fallback and Bedrock readiness.
"""

import requests
import json
import os
from dotenv import load_dotenv

# Load environment
load_dotenv()

BASE_URL = "http://localhost:8000"

def print_header(text):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(text)
    print("=" * 60)

def test_health():
    """Test basic health endpoint"""
    print_header("1. Testing GET /api/health")
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200

def test_rag_health():
    """Test RAG health endpoint"""
    print_header("2. Testing GET /api/health/rag")
    response = requests.get(f"{BASE_URL}/api/health/rag")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Response: {json.dumps(data, indent=2)}")
    
    rag_status = data.get("rag_status", {})
    bedrock_available = rag_status.get("bedrock_available", False)
    local_available = rag_status.get("local_fallback_available", False)
    
    print(f"\n✓ Bedrock Available: {bedrock_available}")
    print(f"✓ Local Fallback Available: {local_available}")
    
    if not bedrock_available:
        print("\n⚠ Bedrock has not returned a verified cloud answer (expected in local testing)")
        print("→ System will use local fallback")
    
    assert response.status_code == 200
    assert local_available, "Local fallback must be available"

def test_ask_with_fallback():
    """Test Ask API with local fallback"""
    print_header("3. Testing POST /api/ask (Local Fallback)")
    
    payload = {
        "question": "What is Kalamkari?",
        "craft_id": "kalamkari"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/ask",
        json=payload
    )
    
    print(f"Status: {response.status_code}")
    data = response.json()
    
    print(f"\nQuestion: {payload['question']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Sources: {len(data.get('sources', []))}")
    print(f"\nAnswer Preview: {data.get('answer', '')[:200]}...")
    
    if data.get('sources'):
        print(f"\nSources:")
        for source in data['sources']:
            print(f"  - {source.get('title', 'Unknown')}")
            print(f"    Type: {source.get('source_type', 'Unknown')}")
    
    assert response.status_code == 200
    assert data.get('grounded') == True
    assert len(data.get('sources', [])) > 0

def test_ask_unsupported():
    """Test Ask API with unsupported question"""
    print_header("4. Testing POST /api/ask (Unsupported Question)")
    
    payload = {
        "question": "What is quantum computing?",
        "craft_id": "kalamkari"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/ask",
        json=payload
    )
    
    print(f"Status: {response.status_code}")
    data = response.json()
    
    print(f"\nQuestion: {payload['question']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Answer: {data.get('answer', '')}")
    
    assert response.status_code == 200
    assert data.get('grounded') == False
    assert len(data.get('sources', [])) == 0

def check_bedrock_configuration():
    """Check if Bedrock is configured"""
    print_header("5. Checking Bedrock Configuration")
    
    kb_id = os.getenv("BEDROCK_KNOWLEDGE_BASE_ID")
    aws_region = os.getenv("AWS_REGION")
    model_id = os.getenv("BEDROCK_MODEL_ID")
    
    print(f"BEDROCK_KNOWLEDGE_BASE_ID: {kb_id or 'NOT SET'}")
    print(f"AWS_REGION: {aws_region or 'NOT SET'}")
    print(f"BEDROCK_MODEL_ID: {model_id or 'NOT SET'}")
    
    if kb_id and kb_id != "your_knowledge_base_id_here":
        print("\n✓ Bedrock configuration found")
        print("→ System should attempt to use Bedrock RAG")
        print("→ Check /api/health/rag to verify connectivity")
    else:
        print("\n⚠ Bedrock not configured")
        print("→ System will use local fallback (expected)")
        print("\nTo enable Bedrock RAG:")
        print("1. Configure a local AWS CLI profile or IAM role; do not paste credentials in .env")
        print("2. Set BEDROCK_KNOWLEDGE_BASE_ID")
        print("3. Restart backend server")
        print("4. Check backend/BEDROCK_SETUP.md for full guide")

def main():
    """Run all tests"""
    print("=" * 60)
    print("RAG Integration Test Suite")
    print("=" * 60)
    
    try:
        test_health()
        test_rag_health()
        test_ask_with_fallback()
        test_ask_unsupported()
        check_bedrock_configuration()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        print("\nRAG Integration Status:")
        print("✓ Backend API operational")
        print("✓ RAG retriever functional")
        print("✓ Local fallback working")
        print("✓ Hallucination control active")
        print("✓ Source attribution working")
        
        # Check if Bedrock is available
        response = requests.get(f"{BASE_URL}/api/health/rag")
        if response.json().get("rag_status", {}).get("bedrock_available"):
            print("✓ Bedrock RAG enabled")
        else:
            print("⚠ Bedrock RAG not enabled (using local fallback)")
        
        print("\n" + "=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        raise SystemExit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        raise SystemExit(1)

if __name__ == "__main__":
    main()
