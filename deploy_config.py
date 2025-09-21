"""
Deployment configuration script for AI Resume Checker
Prepares the application for various hosting platforms
"""

import os
import json
from pathlib import Path

def create_deployment_files():
    """Create necessary deployment configuration files"""
    
    # Create Railway configuration
    railway_config = {
        "build": {
            "builder": "nixpacks"
        },
        "deploy": {
            "healthcheckPath": "/health",
            "healthcheckTimeout": 100,
            "restartPolicyType": "always"
        }
    }
    
    # Create runtime.txt for Python version
    runtime_content = "python-3.11.0"
    
    # Create app.json for easy deployment
    app_json = {
        "name": "AI Resume Relevance Checker",
        "description": "AI-powered resume evaluation system for Innomatics Research Labs",
        "repository": "https://github.com/your-username/resume-checker",
        "logo": "https://cdn.iconscout.com/icon/free/png-256/resume-1956282-1653920.png",
        "keywords": ["ai", "resume", "hr", "recruitment", "python", "fastapi"],
        "website": "https://your-app.herokuapp.com",
        "env": {
            "PORT": {
                "description": "Port for the application",
                "value": "8000"
            },
            "PYTHONPATH": {
                "description": "Python path",
                "value": "/app/backend"
            }
        },
        "formation": {
            "web": {
                "quantity": 1,
                "size": "basic"
            }
        },
        "buildpacks": [
            {
                "url": "heroku/python"
            }
        ]
    }
    
    # Write files
    print("📁 Creating deployment configuration files...")
    
    # Railway config
    with open("../railway.toml", "w") as f:
        f.write(f"""[build]
builder = "nixpacks"

[deploy]
healthcheckPath = "/health"
healthcheckTimeout = 100
restartPolicyType = "always"

[[services]]
name = "resume-checker-api"
source = "backend"

[services.variables]
PORT = "8000"
PYTHONPATH = "/app"
""")
    
    # Runtime for Heroku
    with open("runtime.txt", "w") as f:
        f.write(runtime_content)
    
    # App.json for Heroku
    with open("../app.json", "w") as f:
        json.dump(app_json, f, indent=2)
    
    # Render start script
    with open("render_start.py", "w") as f:
        f.write("""import os
import uvicorn
from simple_main import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(
        "simple_main:app",
        host="0.0.0.0",
        port=port,
        log_level="info"
    )
""")
    
    print("✅ Deployment files created successfully!")
    print("\n📋 Files created:")
    print("   - railway.toml (Railway deployment)")
    print("   - Procfile (Heroku deployment)")
    print("   - runtime.txt (Python version)")
    print("   - app.json (Heroku app config)")
    print("   - render_start.py (Render deployment)")
    
    print("\n🚀 Ready for deployment to:")
    print("   • Railway (Free): https://railway.app")
    print("   • Render (Free): https://render.com")
    print("   • DigitalOcean ($5/month): https://digitalocean.com")
    print("   • AWS/Azure/GCP (Professional)")

if __name__ == "__main__":
    create_deployment_files()