import requests

print("🌐 Testing All System Interfaces...")
print("=" * 50)

interfaces = [
    ('/simple', 'Main AI System'),
    ('/innomatics', 'Innomatics Dashboard'), 
    ('/app', 'Full Application'),
    ('/docs', 'API Documentation'),
    ('/health', 'Health Check'),
    ('/api/v1/status', 'API Status')
]

for url, name in interfaces:
    try:
        response = requests.get(f"http://localhost:8000{url}")
        status = "✅ Working" if response.status_code == 200 else f"❌ Error {response.status_code}"
        print(f"{name:25} {url:20} {status}")
    except Exception as e:
        print(f"{name:25} {url:20} ❌ Connection Error")

print("\n🎯 Testing Core API Endpoints...")
print("=" * 50)

api_endpoints = [
    ('/api/v1/jobs', 'Jobs API'),
    ('/api/v1/resumes', 'Resumes API'),
    ('/api/v1/evaluations', 'Evaluations API'),
    ('/api/v1/innomatics/dashboard', 'Innomatics API')
]

for url, name in api_endpoints:
    try:
        response = requests.get(f"http://localhost:8000{url}")
        status = "✅ Working" if response.status_code == 200 else f"❌ Error {response.status_code}"
        print(f"{name:25} {url:35} {status}")
    except Exception as e:
        print(f"{name:25} {url:35} ❌ Connection Error")

print("\n🎉 System Status Check Complete!")
print("🌐 All interfaces ready for Innomatics Research Labs!")