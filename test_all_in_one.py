import requests
import time

print("🌐 Testing All-in-One Website Interface...")
print("=" * 50)

# Test the all-in-one interface
try:
    response = requests.get("http://localhost:8000/all-in-one", timeout=10)
    if response.status_code == 200:
        print("✅ All-in-One Interface: WORKING")
        print(f"   URL: http://localhost:8000/all-in-one")
        print(f"   Status: {response.status_code}")
        print(f"   Content Length: {len(response.text)} characters")
    else:
        print(f"❌ All-in-One Interface: Error {response.status_code}")
except Exception as e:
    print(f"❌ All-in-One Interface: Connection error - {e}")

print("\n📋 Other Available Interfaces:")
print("=" * 50)

other_interfaces = [
    ("http://localhost:8000/simple", "Simple Interface"),
    ("http://localhost:8000/innomatics", "Innomatics Dashboard"),
    ("http://localhost:8000/health", "Health Check"),
    ("http://localhost:8000/docs", "API Documentation")
]

for url, name in other_interfaces:
    try:
        response = requests.get(url, timeout=5)
        status = "✅ WORKING" if response.status_code == 200 else f"❌ Error {response.status_code}"
        print(f"{name:20} {status}")
    except Exception as e:
        print(f"{name:20} ❌ Error: Connection failed")

print("\n🎯 MAIN URL TO ACCESS:")
print("=" * 50)
print("🚀 ALL-IN-ONE WEBSITE: http://localhost:8000/all-in-one")
print("")
print("Features included:")
print("✅ Dashboard with statistics")
print("✅ Resume analysis with AI")
print("✅ Job management system")
print("✅ Bulk processing capabilities")
print("✅ Innomatics portal for placement teams")
print("✅ Analytics dashboard")
print("✅ API testing interface")
print("")
print("📌 Copy and paste this URL in your browser:")
print("   http://localhost:8000/all-in-one")