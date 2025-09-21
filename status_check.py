"""
System Status Check Script
Validates that the Resume Relevance Checker system is running properly
"""

import requests
import sys
import time

def check_endpoint(url, expected_status=200, description=""):
    """Check if an endpoint is responding correctly"""
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == expected_status:
            print(f"✅ {description}: OK (Status: {response.status_code})")
            return True
        else:
            print(f"❌ {description}: Failed (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ {description}: Error - {str(e)}")
        return False

def main():
    print("🔍 Resume Relevance Checker - System Status Check")
    print("=" * 50)
    
    base_url = "http://localhost:8000"
    all_passed = True
    
    # Test basic endpoints
    endpoints = [
        (f"{base_url}/", "Root API endpoint"),
        (f"{base_url}/health", "Health check"),
        (f"{base_url}/api/v1/status", "API status"),
        (f"{base_url}/api/v1/jobs", "Jobs management"),
        (f"{base_url}/api/v1/resumes", "Resume management"),
        (f"{base_url}/api/v1/evaluations", "Evaluation system"),
        (f"{base_url}/dashboard", "Dashboard UI")
    ]
    
    for url, description in endpoints:
        if not check_endpoint(url, description=description):
            all_passed = False
        time.sleep(0.1)  # Small delay between requests
    
    print("\n" + "=" * 50)
    
    if all_passed:
        print("🎉 All systems operational!")
        print("🌐 API Server: http://localhost:8000")
        print("📊 Dashboard: http://localhost:8000/dashboard")
        print("📚 API Docs: http://localhost:8000/docs")
        return 0
    else:
        print("⚠️  Some issues detected. Please check the server.")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)