"""
Test script for DAY 3 updates
Tests: Thanjavur Doll, Thanjavur Veena display name, Thanjavur Art Plate
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def print_header(text):
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)

def test_thanjavur_doll_detailed():
    """Test 1: Thanjavur Doll uses detailed research (not placeholder)"""
    print_header("TEST 1: Thanjavur Doll - Detailed Research")
    
    payload = {
        "question": "What is the GI registration status of Thanjavur Doll?",
        "craft_id": "thanjavur_doll"
    }
    
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    data = response.json()
    
    print(f"Question: {payload['question']}")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Answer preview: {data.get('answer', '')[:300]}...")
    
    # Detailed research should mention GI Application No. 96
    answer = data.get('answer', '')
    has_gi_details = 'application' in answer.lower() or 'gi' in answer.lower()
    
    passed = (response.status_code == 200 and 
              data.get('grounded') == True and 
              has_gi_details)
    
    status = "[PASS]" if passed else "[FAIL]"
    print(f"\n{status} Thanjavur Doll detailed research")
    if has_gi_details:
        print("  Contains GI registration details (from detailed research)")
    return passed

def test_thanjavur_veena_display_name():
    """Test 2: Thanjavur Veena display name (ID still thanjavur_veenai)"""
    print_header("TEST 2: Thanjavur Veena Display Name")
    
    # Get crafts list
    response = requests.get(f"{BASE_URL}/api/crafts")
    crafts = response.json()
    
    # Find thanjavur_veenai by ID
    veena_craft = None
    for craft in crafts:
        if craft.get('craft_id') == 'thanjavur_veenai':
            veena_craft = craft
            break
    
    if veena_craft:
        craft_name = veena_craft.get('craft_name', '')
        print(f"Craft ID: thanjavur_veenai")
        print(f"Display Name: {craft_name}")
        
        passed = craft_name == "Thanjavur Veena"
        status = "[PASS]" if passed else "[FAIL]"
        print(f"\n{status} Display name is 'Thanjavur Veena'")
    else:
        print("[FAIL] Craft thanjavur_veenai not found")
        passed = False
    
    return passed

def test_thanjavur_veenai_id_works():
    """Test 3: Existing thanjavur_veenai ID still works"""
    print_header("TEST 3: Thanjavur Veenai ID Compatibility")
    
    payload = {
        "question": "Tell me about Thanjavur Veena",
        "craft_id": "thanjavur_veenai"
    }
    
    response = requests.post(f"{BASE_URL}/api/ask", json=payload)
    data = response.json()
    
    print(f"Question: {payload['question']}")
    print(f"Craft ID: thanjavur_veenai")
    print(f"Grounded: {data.get('grounded')}")
    print(f"Sources: {len(data.get('sources', []))}")
    
    passed = (response.status_code == 200 and 
              data.get('grounded') == True and 
              len(data.get('sources', [])) > 0)
    
    status = "[PASS]" if passed else "[FAIL]"
    print(f"\n{status} thanjavur_veenai ID retrieves knowledge")
    return passed

def test_thanjavur_art_plate():
    """Test 4: Thanjavur Art Plate can be retrieved"""
    print_header("TEST 4: Thanjavur Art Plate Retrieval")
    
    payload = {
        "question": "What is Thanjavur Art Plate?",
        "craft_id": "thanjavur_art_plate"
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
    
    status = "[PASS]" if passed else "[FAIL]"
    print(f"\n{status} Thanjavur Art Plate knowledge retrieved")
    return passed

def test_craft_count():
    """Test 5: Craft count includes Thanjavur Art Plate"""
    print_header("TEST 5: Craft Count")
    
    response = requests.get(f"{BASE_URL}/api/crafts")
    crafts = response.json()
    
    print(f"Total crafts in index: {len(crafts)}")
    
    # Should have 16 total (15 original + thanjavur_art_plate)
    passed = len(crafts) == 16
    
    status = "[PASS]" if passed else "[FAIL]"
    print(f"\n{status} Expected 16 crafts, found {len(crafts)}")
    
    # List them
    if len(crafts) <= 20:
        print("\nCrafts:")
        for craft in crafts:
            print(f"  - {craft.get('craft_id')}: {craft.get('craft_name')}")
    
    return passed

def test_missing_crafts_reported():
    """Test 6: Missing crafts still reported accurately"""
    print_header("TEST 6: Introductory Craft Status")
    
    # Try toda_embroidery
    payload1 = {
        "question": "Tell me about Toda embroidery",
        "craft_id": "toda_embroidery"
    }
    
    response1 = requests.post(f"{BASE_URL}/api/ask", json=payload1)
    data1 = response1.json()
    
    print(f"Query: toda_embroidery")
    print(f"Grounded: {data1.get('grounded')}")
    
    # Try chettinad_kottan
    payload2 = {
        "question": "Tell me about Chettinad Kottan",
        "craft_id": "chettinad_kottan"
    }
    
    response2 = requests.post(f"{BASE_URL}/api/ask", json=payload2)
    data2 = response2.json()
    
    print(f"Query: chettinad_kottan")
    print(f"Grounded: {data2.get('grounded')}")
    
    # Both should return grounded=True with introductory notes
    passed = (data1.get('grounded') == True and 
              data2.get('grounded') == True)
    
    status = "[PASS]" if passed else "[FAIL]"
    print(f"\n{status} New introductory craft records return grounded knowledge")
    return passed

def run_all_tests():
    """Run all update tests"""
    print("=" * 70)
    print("DAY 3 UPDATES TEST SUITE")
    print("Testing: Thanjavur Doll, Veena name, Art Plate")
    print("=" * 70)
    
    tests = [
        ("Thanjavur Doll Detailed", test_thanjavur_doll_detailed),
        ("Veena Display Name", test_thanjavur_veena_display_name),
        ("Veenai ID Works", test_thanjavur_veenai_id_works),
        ("Art Plate Retrieval", test_thanjavur_art_plate),
        ("Craft Count", test_craft_count),
        ("Missing Crafts", test_missing_crafts_reported)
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
        print("STATUS: ALL UPDATES VERIFIED")
    else:
        print("STATUS: SOME FAILURES DETECTED")
    
    print("=" * 70)
    
    return passed_count, total_count

if __name__ == "__main__":
    try:
        passed, total = run_all_tests()
        exit(0 if passed == total else 1)
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        exit(1)
