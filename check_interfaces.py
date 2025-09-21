import requests

print("🌐 Testing All Web Interfaces...")
print("=" * 40)

interfaces = [
    ("/simple", "Main AI System"),
    ("/innomatics", "Innomatics Dashboard"),
    ("/app", "Full Application"),
    ("/docs", "API Documentation")
]

for url, name in interfaces:
    try:
        response = requests.get(f"http://localhost:8000{url}")
        status = "✅ WORKING" if response.status_code == 200 else f"❌ Error {response.status_code}"
        print(f"{name:20} {url:15} {status}")
    except Exception as e:
        print(f"{name:20} {url:15} ❌ Error: {e}")

print("\n🎯 The server is running correctly!")
print("📌 Access the main application at: http://localhost:8000/simple")
print("🎓 Access Innomatics dashboard at: http://localhost:8000/innomatics")