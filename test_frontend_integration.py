"""
Frontend Integration Test
Tests that verify frontend can communicate with backend
"""

import requests
import json

BACKEND_URL = "http://localhost:8000"

def print_test(name, passed, details=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status} - {name}")
    if details:
        print(f"   {details}")

def test_backend_health():
    """Verify backend is accessible"""
    print("\n1. Backend Health Check")
    try:
        response = requests.get(f"{BACKEND_URL}/api/health", timeout=5)
        passed = response.status_code == 200
        print_test("Backend accessible", passed, f"Status: {response.status_code}")
        return passed
    except Exception as e:
        print_test("Backend accessible", False, str(e))
        return False

def test_crafts_list():
    """Verify craft list endpoint"""
    print("\n2. Craft List Retrieval")
    try:
        response = requests.get(f"{BACKEND_URL}/api/crafts", timeout=5)
        crafts = response.json()
        passed = response.status_code == 200 and len(crafts) > 0
        print_test("Craft list endpoint", passed, f"Found {len(crafts)} crafts")
        
        if passed and len(crafts) > 0:
            print(f"   Sample crafts: {', '.join([c['craft_name'] for c in crafts[:3]])}")
        
        return passed, crafts[0]['craft_id'] if passed and crafts else None
    except Exception as e:
        print_test("Craft list endpoint", False, str(e))
        return False, None

def test_craft_detail(craft_id):
    """Verify individual craft details"""
    print(f"\n3. Craft Detail - {craft_id}")
    try:
        response = requests.get(f"{BACKEND_URL}/api/crafts/{craft_id}", timeout=5)
        craft = response.json()
        passed = response.status_code == 200 and 'craft_name' in craft
        print_test("Craft detail endpoint", passed, 
                  f"Name: {craft.get('craft_name', 'N/A')}")
        return passed
    except Exception as e:
        print_test("Craft detail endpoint", False, str(e))
        return False

def test_ask_artisan_relevant(craft_id):
    """Test Ask the Artisan with relevant question"""
    print(f"\n4. Ask Artisan - Relevant Question ({craft_id})")
    try:
        payload = {
            "question": "What materials are used in this craft?",
            "craft_id": craft_id
        }
        response = requests.post(f"{BACKEND_URL}/api/ask", json=payload, timeout=10)
        data = response.json()
        
        passed = (response.status_code == 200 and 
                 data.get('grounded') == True and
                 len(data.get('answer', '')) > 50)
        
        print_test("Relevant question", passed, 
                  f"Grounded: {data.get('grounded')}, Sources: {len(data.get('sources', []))}")
        
        if passed:
            print(f"   Answer preview: {data.get('answer', '')[:100]}...")
            if data.get('sources'):
                print(f"   Source attribution available: {len(data.get('sources'))} sources")
        
        return passed
    except Exception as e:
        print_test("Relevant question", False, str(e))
        return False

def test_ask_artisan_unrelated():
    """Test Ask the Artisan with unrelated question"""
    print("\n5. Ask Artisan - Unrelated Question")
    try:
        payload = {
            "question": "What is the weather today?",
            "craft_id": "thanjavur_doll"
        }
        response = requests.post(f"{BACKEND_URL}/api/ask", json=payload, timeout=10)
        data = response.json()
        
        passed = (response.status_code == 200 and 
                 data.get('grounded') == False and
                 len(data.get('sources', [])) == 0)
        
        print_test("Unrelated question handling", passed, 
                  f"Correctly rejected: {data.get('grounded') == False}")
        
        if passed:
            print(f"   Response: {data.get('answer', '')[:100]}...")
        
        return passed
    except Exception as e:
        print_test("Unrelated question handling", False, str(e))
        return False

def test_missing_craft_data():
    """Test craft with no knowledge data"""
    print("\n6. Missing Craft Data Handling")
    try:
        # Deliberately unknown craft ID has no ingested knowledge
        payload = {
            "question": "Tell me about this craft",
            "craft_id": "unknown_craft"
        }
        response = requests.post(f"{BACKEND_URL}/api/ask", json=payload, timeout=10)
        data = response.json()
        
        passed = (response.status_code == 200 and 
                 data.get('grounded') == False)
        
        print_test("Missing data handling", passed, 
                  "System does not fabricate knowledge")
        
        return passed
    except Exception as e:
        print_test("Missing data handling", False, str(e))
        return False

def test_cors_headers():
    """Verify CORS headers are set"""
    print("\n7. CORS Configuration")
    try:
        # Send request with Origin header to trigger CORS
        headers = {'Origin': 'http://localhost:5173'}
        response = requests.get(f"{BACKEND_URL}/api/health", headers=headers)
        cors_header = response.headers.get('Access-Control-Allow-Origin')
        passed = cors_header is not None
        print_test("CORS headers", passed, f"Origin: {cors_header}")
        return passed
    except Exception as e:
        print_test("CORS headers", False, str(e))
        return False

def main():
    print("=" * 70)
    print("FRONTEND INTEGRATION TEST SUITE")
    print("Verifies frontend can communicate with backend")
    print("=" * 70)
    
    results = []
    
    # Test 1: Backend health
    results.append(("Backend Health", test_backend_health()))
    
    # Test 2: Get craft list
    passed, craft_id = test_crafts_list()
    results.append(("Craft List", passed))
    
    if not craft_id:
        print("\n⚠️  Cannot continue - no crafts available")
        return False
    
    # Test 3: Get craft detail
    results.append(("Craft Detail", test_craft_detail(craft_id)))
    
    # Test 4: Ask relevant question
    results.append(("Ask Relevant", test_ask_artisan_relevant(craft_id)))
    
    # Test 5: Ask unrelated question
    results.append(("Ask Unrelated", test_ask_artisan_unrelated()))
    
    # Test 6: Missing craft data
    results.append(("Missing Data", test_missing_craft_data()))
    
    # Test 7: CORS
    results.append(("CORS", test_cors_headers()))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    for test_name, passed in results:
        status = "✅" if passed else "❌"
        print(f"{status} {test_name}")
    
    print("\n" + "=" * 70)
    print(f"RESULTS: {passed_count}/{total_count} tests passed")
    
    if passed_count == total_count:
        print("✅ ALL TESTS PASSED - Frontend integration verified")
    else:
        print(f"⚠️  {total_count - passed_count} test(s) failed")
    
    print("=" * 70)
    
    return passed_count == total_count

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        exit(1)
    except Exception as e:
        print(f"\n\n❌ Fatal error: {e}")
        exit(1)
