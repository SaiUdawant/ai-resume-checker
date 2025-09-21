import requests
import time

print("🌐 WORKING URLs - Server Status Check")
print("=" * 50)

# Check if server is responding
try:
    root_response = requests.get("http://localhost:8000", timeout=5)
    print("✅ Server is RUNNING and responding")
    print(f"   Root URL shows: {root_response.json()['message']}")
except Exception as e:
    print(f"❌ Server not responding: {e}")
    exit(1)

print("\n📋 CORRECT URLs to Access Web Interfaces:")
print("=" * 50)

interfaces = [
    ("http://localhost:8000/simple", "Main AI Resume System", "Complete resume evaluation interface"),
    ("http://localhost:8000/innomatics", "Innomatics Dashboard", "Placement team interface for bulk processing"),
    ("http://localhost:8000/app", "Full Application", "Modern React-style interface"),
    ("http://localhost:8000/docs", "API Documentation", "Interactive Swagger interface")
]

for url, name, description in interfaces:
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print(f"✅ {name}")
            print(f"   URL: {url}")
            print(f"   Description: {description}")
            print()
        else:
            print(f"❌ {name} - Error {response.status_code}")
    except Exception as e:
        print(f"❌ {name} - Connection error")

print("🎯 IMPORTANT:")
print("   • DO NOT use: http://localhost:8000 (shows JSON)")
print("   • USE INSTEAD: http://localhost:8000/simple (shows web interface)")
print("\n🚀 Copy and paste this URL in your browser:")
print("   http://localhost:8000/simple")