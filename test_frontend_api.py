"""
Test script to verify all API endpoints work correctly for the frontend
"""

import requests
import json

def test_endpoint(method, url, data=None):
    """Test an API endpoint and return the result"""
    try:
        if method == 'GET':
            response = requests.get(url)
        elif method == 'POST':
            response = requests.post(url, json=data)
        
        print(f"{method} {url}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)[:200]}...")
            print("✅ SUCCESS\n")
            return True
        else:
            print(f"❌ FAILED: {response.text}")
            print()
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        print()
        return False

def main():
    print("🔍 Testing Frontend API Endpoints")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    results = []
    
    # Test basic endpoints
    endpoints = [
        ("GET", f"{base_url}/health"),
        ("GET", f"{base_url}/api/v1/status"),
        ("GET", f"{base_url}/api/v1/jobs"),
        ("GET", f"{base_url}/api/v1/resumes"),
        ("GET", f"{base_url}/api/v1/evaluations"),
    ]
    
    for method, url in endpoints:
        success = test_endpoint(method, url)
        results.append(success)
    
    # Test POST endpoints with sample data
    print("Testing POST endpoints with sample data:")
    print("-" * 40)
    
    # Test job creation
    job_data = {
        "title": "Test Frontend Developer",
        "company": "Test Company",
        "description": "Test job description",
        "requirements": ["JavaScript", "React", "CSS"]
    }
    success = test_endpoint("POST", f"{base_url}/api/v1/jobs", job_data)
    results.append(success)
    
    # Test resume creation
    resume_data = {
        "candidate_name": "Test Candidate",
        "email": "test@example.com",
        "phone": "+1-555-0000",
        "skills": ["JavaScript", "React", "Node.js"],
        "experience_years": 3
    }
    success = test_endpoint("POST", f"{base_url}/api/v1/resumes", resume_data)
    results.append(success)
    
    # Test evaluation
    success = test_endpoint("POST", f"{base_url}/api/v1/evaluations/evaluate?job_id=1&resume_id=1")
    results.append(success)
    
    print("=" * 50)
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"🎉 All {total} tests passed! Frontend API is working correctly.")
    else:
        print(f"⚠️  {passed}/{total} tests passed. Some issues detected.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)