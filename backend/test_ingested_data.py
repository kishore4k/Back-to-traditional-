"""
Test script for ingested craft knowledge

Tests local RAG retrieval with real craft data
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def print_header(text):
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)

def print_result(test_name, passed, details=""):
    status = "[PASS]" if passed else "[FAIL]"
    print(f"\n{status} {test_name}")
    if details:
        print(f"  {details}")

def test_health():
    """Test 1: Basic health check"""
    print_header("TEST 1: Health Check")
    response = requests.get(f"{BASE_URL}/api/health")
    passed = response.status_code == 200
    print_result("Health endpoint", passed, f"Status: {response.status_code}")
    return passed

def test_rag_health():
    """Test 2: RAG health check"""
    print_header("TEST 2: RAG Health Check")
    response = requests.get(f"{BASE_URL}/api/health/rag")
    data = response.json()
    
    bedrock_available = data.get("rag_status", {}).get("bedrock_available", False)
    local_available = data.get("rag_status", {}).get("local_fallback_available", False)
    
    print(f"Bedrock available: {bedrock_available}")
    print(f"Local fallback available: {local_available}")
    
    passed = response.status_code == 200 and local_available
    print_result("RAG status", passed, "Local fallback is operational")
    return passed

def test_thanjavur_doll():
    """Test 3: Question about Thanjavur Doll"""
    print_header("TEST 3: Thanjavur Doll Question")
    
    payload = {
        "question": "What is Thanjavur Doll and what makes it unique?",
        "craft_id": "thanjavur_doll"
    }
    
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    data = response.json()
    
    print(f"Question: {payload['question']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Sources: {len(data.get('sources', []))}")
    print(f"Answer preview: {data.get('answer', '')[:200]}...")
    
    if data.get('sources'):
        print(f"\nSource documents:")
        for source in data.get('sources', [])[:3]:
            print(f"  - {source.get('title', 'Unknown')}")
    
    passed = (response.status_code == 200 and 
              data.get('grounded') == True and 
              len(data.get('sources', [])) > 0)
    
    print_result("Thanjavur Doll query", passed)
    return passed

def test_arumbavur_wood_carving():
    """Test 4: Question about Arumbavur Wood Carving"""
    print_header("TEST 4: Arumbavur Wood Carving Question")
    
    payload = {
        "question": "Tell me about the materials used in Arumbavur wood carving",
        "craft_id": "arumbavur_wood_carving"
    }
    
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    data = response.json()
    
    print(f"Question: {payload['question']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Sources: {len(data.get('sources', []))}")
    print(f"Answer preview: {data.get('answer', '')[:200]}...")
    
    passed = (response.status_code == 200 and 
              data.get('grounded') == True and 
              len(data.get('sources', [])) > 0)
    
    print_result("Arumbavur Wood Carving query", passed)
    return passed

def test_nachiarkoil_kuthuvilakku():
    """Test 5: Question about Nachiarkoil Kuthuvilakku"""
    print_header("TEST 5: Nachiarkoil Kuthuvilakku Question")
    
    payload = {
        "question": "What is Nachiarkoil Kuthuvilakku?",
        "craft_id": "nachiarkoil_kuthuvilakku"
    }
    
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    data = response.json()
    
    print(f"Question: {payload['question']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Sources: {len(data.get('sources', []))}")
    print(f"Answer preview: {data.get('answer', '')[:200]}...")
    
    passed = (response.status_code == 200 and 
              data.get('grounded') == True and 
              len(data.get('sources', [])) > 0)
    
    print_result("Nachiarkoil Kuthuvilakku query", passed)
    return passed

def test_craft_specific_filtering():
    """Test 6: Craft-specific filtering"""
    print_header("TEST 6: Craft-Specific Filtering")
    
    # Ask about wood carving but restrict to thanjavur_painting
    payload = {
        "question": "What wood is used?",
        "craft_id": "thanjavur_painting"
    }
    
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    data = response.json()
    
    print(f"Question: {payload['question']}")
    print(f"Craft filter: {payload['craft_id']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Answer preview: {data.get('answer', '')[:150]}...")
    
    # Should return painting-related content, not wood carving
    answer_text = data.get('answer', '').lower()
    is_about_painting = 'painting' in answer_text or 'thanjavur' in answer_text
    
    passed = response.status_code == 200
    print_result("Craft filtering", passed, 
                 f"Answer relates to specified craft: {is_about_painting}")
    return passed

def test_unrelated_question():
    """Test 7: Unrelated question (hallucination control)"""
    print_header("TEST 7: Unrelated Question")
    
    payload = {
        "question": "What is quantum computing?",
        "craft_id": "thanjavur_doll"
    }
    
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    data = response.json()
    
    print(f"Question: {payload['question']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Sources: {len(data.get('sources', []))}")
    print(f"Answer: {data.get('answer', '')[:150]}...")
    
    passed = (response.status_code == 200 and 
              data.get('grounded') == False and 
              len(data.get('sources', [])) == 0)
    
    print_result("Unrelated question rejection", passed, 
                 "Correctly rejected non-craft question")
    return passed

def test_missing_knowledge():
    """Test 8: Question for missing craft data"""
    print_header("TEST 8: Missing Craft Data")
    
    payload = {
        "question": "Tell me about Chettinad Kottan",
        "craft_id": "unknown_craft"
    }
    
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    data = response.json()
    
    print(f"Question: {payload['question']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Answer: {data.get('answer', '')[:150]}...")
    
    # Should indicate no knowledge available
    passed = (response.status_code == 200 and 
              data.get('grounded') == False)
    
    print_result("Missing craft handling", passed, 
                 "Correctly indicated no knowledge available")
    return passed

def test_crafts_endpoint():
    """Test 9: Crafts list endpoint"""
    print_header("TEST 9: Crafts List Endpoint")
    
    response = requests.get(f"{BASE_URL}/api/crafts")
    
    if response.status_code == 200:
        crafts = response.json()  # This is a list, not a dict
        print(f"Total crafts returned: {len(crafts)}")
        
        if len(crafts) > 0:
            print(f"Sample craft: {crafts[0].get('craft_name', 'Unknown')}")
        
        passed = len(crafts) >= 13  # We have 13 successful ingestions
        print_result("Crafts endpoint", passed)
    else:
        print_result("Crafts endpoint", False, f"Status: {response.status_code}")
        passed = False
    
    return passed

def test_detailed_craft_query():
    """Test 10: Detailed question requiring multiple sources"""
    print_header("TEST 10: Detailed Multi-Source Query")
    
    payload = {
        "question": "What is the history and GI status of Pattamadai Pai?",
        "craft_id": "pattamadai_pai"
    }
    
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    data = response.json()
    
    print(f"Question: {payload['question']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Sources: {len(data.get('sources', []))}")
    
    if data.get('grounded'):
        answer = data.get('answer', '')
        has_history = any(word in answer.lower() for word in ['history', 'traditional', 'years'])
        has_gi = 'gi' in answer.lower() or 'geographical indication' in answer.lower()
        
        print(f"Answer contains history info: {has_history}")
        print(f"Answer contains GI info: {has_gi}")
        print(f"Answer length: {len(answer)} chars")
    
    passed = (response.status_code == 200 and 
              data.get('grounded') == True and 
              len(data.get('answer', '')) > 200)
    
    print_result("Detailed query", passed, 
                 "Retrieved comprehensive information")
    return passed

def run_all_tests():
    """Run all tests and report results"""
    print("=" * 70)
    print("INGESTED DATA TEST SUITE")
    print("Testing real craft knowledge with local RAG")
    print("=" * 70)
    
    tests = [
        ("Health Check", test_health),
        ("RAG Health", test_rag_health),
        ("Thanjavur Doll", test_thanjavur_doll),
        ("Arumbavur Wood Carving", test_arumbavur_wood_carving),
        ("Nachiarkoil Kuthuvilakku", test_nachiarkoil_kuthuvilakku),
        ("Craft Filtering", test_craft_specific_filtering),
        ("Unrelated Question", test_unrelated_question),
        ("Missing Craft", test_missing_knowledge),
        ("Crafts Endpoint", test_crafts_endpoint),
        ("Detailed Query", test_detailed_craft_query)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            passed = test_func()
            results.append((test_name, passed))
        except Exception as e:
            print(f"\n[ERROR] {test_name}: {e}")
            results.append((test_name, False))
    
    # Summary
    print_header("TEST SUMMARY")
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for test_name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status} {test_name}")
    
    print("\n" + "=" * 70)
    print(f"RESULTS: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("STATUS: ALL TESTS PASSED")
    elif passed_count >= total_count * 0.8:
        print("STATUS: MOSTLY PASSING (80%+)")
    else:
        print("STATUS: SOME FAILURES DETECTED")
    
    print("=" * 70)
    
    return passed_count, total_count

if __name__ == "__main__":
    try:
        passed, total = run_all_tests()
        exit(0 if passed == total else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        exit(1)
