"""
Quick API Test Script for Back to Traditional Backend
Run this to verify all endpoints are working correctly
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("\n1. Testing GET /api/health")
    response = requests.get(f"{BASE_URL}/api/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    assert response.status_code == 200

def test_get_crafts():
    """Test get all crafts"""
    print("\n2. Testing GET /api/crafts")
    response = requests.get(f"{BASE_URL}/api/crafts")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {len(data)} craft(s)")
    if data:
        print(f"First craft: {data[0].get('craft_name', data[0].get('name'))}")
    assert response.status_code == 200
    assert len(data) > 0

def test_get_craft_detail():
    """Test get craft detail"""
    print("\n3. Testing GET /api/crafts/kalamkari")
    response = requests.get(f"{BASE_URL}/api/crafts/kalamkari")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Craft: {data['name']}")
    print(f"Region: {data['region']}")
    assert response.status_code == 200
    assert data['craft_id'] == 'kalamkari'

def test_get_lessons():
    """Test get craft lessons"""
    print("\n4. Testing GET /api/crafts/kalamkari/lessons")
    response = requests.get(f"{BASE_URL}/api/crafts/kalamkari/lessons")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {len(data)} lesson(s)")
    assert response.status_code == 200
    assert len(data) > 0

def test_get_knowledge():
    """Test get craft knowledge"""
    print("\n5. Testing GET /api/crafts/kalamkari/knowledge")
    response = requests.get(f"{BASE_URL}/api/crafts/kalamkari/knowledge")
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Found {data['knowledge_count']} knowledge record(s)")
    assert response.status_code == 200

def test_ask_supported():
    """Test Ask API with supported question"""
    print("\n6. Testing POST /api/ask - Supported Question")
    payload = {
        "question": "What is Kalamkari?",
        "craft_id": "kalamkari"
    }
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Grounded: {data['grounded']}")
    print(f"Sources: {len(data['sources'])}")
    print(f"Answer preview: {data['answer'][:100]}...")
    assert response.status_code == 200
    assert data['grounded'] == True
    assert len(data['sources']) > 0

def test_ask_unsupported():
    """Test Ask API with unsupported question"""
    print("\n7. Testing POST /api/ask - Unsupported Question")
    payload = {
        "question": "Who invented quantum computing?",
        "craft_id": "kalamkari"
    }
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Grounded: {data['grounded']}")
    print(f"Answer: {data['answer']}")
    assert response.status_code == 200
    assert data['grounded'] == False
    assert len(data['sources']) == 0

def test_materials_question():
    """Test Ask API with materials question"""
    print("\n8. Testing POST /api/ask - Materials Question")
    payload = {
        "question": "What materials are used in Kalamkari?",
        "craft_id": "kalamkari"
    }
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    print(f"Status: {response.status_code}")
    data = response.json()
    print(f"Grounded: {data['grounded']}")
    print(f"Sources: {len(data['sources'])}")
    assert response.status_code == 200
    assert data['grounded'] == True

def main():
    """Run all tests"""
    print("=" * 60)
    print("Back to Traditional API Tests")
    print("=" * 60)
    
    try:
        test_health()
        test_get_crafts()
        test_get_craft_detail()
        test_get_lessons()
        test_get_knowledge()
        test_ask_supported()
        test_ask_unsupported()
        test_materials_question()
        
        print("\n" + "=" * 60)
        print("✅ ALL TESTS PASSED")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}")
        raise SystemExit(1)
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        raise SystemExit(1)

if __name__ == "__main__":
    main()
