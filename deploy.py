#!/usr/bin/env python3
"""
🚀 One-Click Deployment Script for AI Resume Checker
This script helps you deploy your all-in-one website to various platforms
"""

import os
import subprocess
import json
import webbrowser
from pathlib import Path

def print_banner():
    print("🚀" + "="*60 + "🚀")
    print("    AI RESUME CHECKER - LIVE DEPLOYMENT ASSISTANT")
    print("🚀" + "="*60 + "🚀")
    print()

def check_git_status():
    """Check if git is initialized and files are ready"""
    try:
        result = subprocess.run(['git', 'status'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Git not initialized. Initializing...")
            subprocess.run(['git', 'init'], check=True)
            subprocess.run(['git', 'add', '.'], check=True)
            subprocess.run(['git', 'commit', '-m', 'Initial commit - All-in-One Resume Website'], check=True)
            print("✅ Git initialized and files committed!")
        else:
            print("✅ Git repository is ready!")
        return True
    except Exception as e:
        print(f"❌ Git error: {e}")
        return False

def check_files():
    """Check if all required files exist"""
    required_files = [
        'simple_main.py',
        'all-in-one.html', 
        'requirements.txt',
        'Procfile',
        'railway.toml'
    ]
    
    missing_files = []
    for file in required_files:
        if not Path(file).exists():
            missing_files.append(file)
    
    if missing_files:
        print(f"❌ Missing files: {', '.join(missing_files)}")
        return False
    
    print("✅ All deployment files are ready!")
    return True

def show_deployment_options():
    """Show available deployment platforms"""
    print("\n🌐 DEPLOYMENT OPTIONS:")
    print("="*50)
    print("1. 🚄 Railway.app (RECOMMENDED)")
    print("   • FREE with $5/month credit")
    print("   • Automatic deployments")
    print("   • Custom domains available")
    print("   • 5-minute setup")
    print()
    print("2. 🎨 Render.com")
    print("   • FREE tier available")
    print("   • GitHub integration")
    print("   • SSL included")
    print()
    print("3. ⚡ Vercel")
    print("   • Ultra-fast global CDN")
    print("   • FREE for personal projects")
    print("   • Edge functions")
    print()
    print("4. 💰 DigitalOcean ($5/month)")
    print("   • Professional hosting")
    print("   • Managed databases")
    print("   • Business features")
    print()

def deploy_railway():
    """Guide user through Railway deployment"""
    print("\n🚄 RAILWAY DEPLOYMENT GUIDE:")   
    print("="*40)
    print("1. 📂 Push your code to GitHub:")
    print("   • Go to https://github.com")
    print("   • Create new repository: 'ai-resume-checker'")
    print("   • Make it PUBLIC (for free hosting)")
    print()
    
    print("2. 🔗 Connect to Railway:")
    print("   • Go to https://railway.app")
    print("   • Sign up with GitHub account")
    print("   • Click 'Deploy from GitHub'")
    print("   • Select your 'ai-resume-checker' repository")
    print("   • Click 'Deploy Now'")
    print()
    
    print("3. 🌐 Your live URLs will be:")
    print("   • All-in-One: https://your-app.railway.app/all-in-one")
    print("   • Simple Interface: https://your-app.railway.app/simple")
    print("   • API Docs: https://your-app.railway.app/docs")
    print()
    
    # Open browser to help user
    try:
        open_browser = input("🌐 Open Railway in browser? (y/n): ").lower().strip()
        if open_browser == 'y':
            webbrowser.open('https://railway.app')
            print("✅ Browser opened to Railway.app")
    except:
        pass

def deploy_render():
    """Guide user through Render deployment"""
    print("\n🎨 RENDER DEPLOYMENT GUIDE:")
    print("="*40)
    print("1. 📂 Ensure code is on GitHub")
    print("2. 🔗 Go to https://render.com")
    print("3. 📋 Create Web Service:")
    print("   • Connect GitHub repository")
    print("   • Environment: Python 3")
    print("   • Build Command: pip install -r requirements.txt")
    print("   • Start Command: uvicorn simple_main:app --host 0.0.0.0 --port $PORT")
    print("4. 🚀 Deploy!")
    print()
    print("🌐 Live URL: https://ai-resume-checker.onrender.com/all-in-one")
    
    try:
        open_browser = input("🌐 Open Render in browser? (y/n): ").lower().strip()
        if open_browser == 'y':
            webbrowser.open('https://render.com')
            print("✅ Browser opened to Render.com")
    except:
        pass

def deploy_vercel():
    """Guide user through Vercel deployment"""
    print("\n⚡ VERCEL DEPLOYMENT GUIDE:")
    print("="*40)
    print("1. 📂 Ensure code is on GitHub")
    print("2. 🔗 Go to https://vercel.com")
    print("3. 📋 Import Project from GitHub")
    print("4. ⚙️ Configure:")
    print("   • Framework: Other")
    print("   • Build Command: pip install -r requirements.txt") 
    print("   • Output Directory: .")
    print("5. 🚀 Deploy!")
    print()
    print("🌐 Live URL: https://ai-resume-checker.vercel.app/all-in-one")
    
    try:
        open_browser = input("🌐 Open Vercel in browser? (y/n): ").lower().strip()
        if open_browser == 'y':
            webbrowser.open('https://vercel.com')
            print("✅ Browser opened to Vercel.com")
    except:
        pass

def show_github_commands():
    """Show git commands to push to GitHub"""
    print("\n📂 PUSH TO GITHUB:")
    print("="*30)
    print("Run these commands in your terminal:")
    print()
    print("git add .")
    print("git commit -m 'Ready for live deployment'")
    print("git remote add origin https://github.com/USERNAME/ai-resume-checker.git")
    print("git branch -M main") 
    print("git push -u origin main")
    print()
    print("⚠️ Replace 'USERNAME' with your GitHub username")
    
def show_success_message():
    """Show success message with live URLs"""
    print("\n🎉 DEPLOYMENT READY!")
    print("="*50)
    print("Your AI Resume Checker is ready to go live with:")
    print()
    print("✅ All-in-One Interface - Complete unified website")
    print("✅ Resume Analysis - AI-powered evaluation")
    print("✅ Job Management - Create and manage positions")
    print("✅ Bulk Processing - Handle multiple resumes")
    print("✅ Innomatics Portal - Multi-location support")
    print("✅ Analytics Dashboard - Performance insights")
    print("✅ API Testing - Interactive endpoints")
    print()
    print("🌐 Once deployed, your website will be accessible at:")
    print("   https://your-app-name.platform.com/all-in-one")
    print()
    print("📱 Mobile responsive and works on all devices!")
    print("🔒 HTTPS enabled by default!")
    print("🚀 Auto-deployment on code changes!")

def main():
    """Main deployment assistant"""
    print_banner()
    
    # Check if we're in the right directory
    if not Path('simple_main.py').exists():
        print("❌ Please run this script from the backend directory")
        print("   cd d:\\Hack\\backend")
        return
    
    # Pre-flight checks
    print("🔍 PRE-FLIGHT CHECKS:")
    print("-" * 30)
    
    if not check_files():
        print("❌ Missing required files. Please ensure all files are present.")
        return
    
    if not check_git_status():
        print("❌ Git setup failed. Please check git installation.")
        return
    
    print("\n✅ ALL CHECKS PASSED! Ready for deployment!")
    
    # Show deployment options
    show_deployment_options()
    
    # Get user choice
    while True:
        try:
            choice = input("\n🚀 Choose deployment platform (1-4): ").strip()
            
            if choice == '1':
                deploy_railway()
                break
            elif choice == '2':
                deploy_render()
                break
            elif choice == '3':
                deploy_vercel()
                break
            elif choice == '4':
                print("\n💰 DigitalOcean setup requires more configuration.")
                print("   Please refer to DEPLOYMENT_GUIDE.md for detailed steps.")
                break
            else:
                print("❌ Invalid choice. Please enter 1, 2, 3, or 4.")
        except KeyboardInterrupt:
            print("\n\n👋 Deployment cancelled.")
            return
    
    # Show GitHub commands
    show_github_commands()
    
    # Show success message
    show_success_message()
    
    print("\n📚 For detailed guides, check:")
    print("   • LIVE_DEPLOYMENT_GUIDE.md")
    print("   • DEPLOYMENT_GUIDE.md")

if __name__ == "__main__":
    main()