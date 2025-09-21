# 🎯 AI Resume Relevance Checker - All-in-One Platform

## 🚀 Professional AI-Powered Resume Evaluation System

A comprehensive, unified platform for automated resume analysis with AI-powered scoring, job management, bulk processing, and multi-location support for placement teams.

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.68.0%2B-green)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![GitHub Pages](https://img.shields.io/badge/GitHub-Pages-blue)](https://pages.github.com/)
[![Deployment](https://img.shields.io/badge/Deployment-Railway-green)](https://railway.app)

## 🌟 Key Features

### 🤖 AI-Powered Resume Analysis
- **Weighted Scoring Algorithm** (40% Skills, 25% Experience, 15% Education, 10% Projects, 10% Certifications)
- **Multi-Format Support** (PDF, DOCX, TXT)
- **Skill Matching** with 50+ technical skills database
- **Semantic Analysis** for contextual understanding
- **Detailed Feedback** with actionable insights

### 📊 All-in-One Unified Interface
- **Dashboard** with real-time statistics
- **Resume Checker** with drag & drop uploads
- **Job Management** system with location filtering
- **Bulk Processing** for multiple resumes
- **Innomatics Portal** for placement teams
- **Analytics Dashboard** with performance metrics
- **API Testing** tools with interactive endpoints

### 🏢 Innomatics Research Labs Support
- **Multi-Location Management** (Hyderabad, Bangalore, Pune, Delhi NCR)
- **Weekly Batch Scheduling** across locations
- **Candidate Pipeline** tracking
- **Placement Team Dashboard** with specialized metrics
- **Bulk Processing** capabilities for thousands of resumes

## 🎯 Live Demo

### GitHub Pages Static Demo
```
https://your-username.github.io/ai-resume-checker
```

### All-in-One Interface (Full Application)
```
https://your-app.railway.app/all-in-one
```

### Other Interfaces
- **Simple Interface**: `https://your-app.railway.app/simple`
- **Innomatics Portal**: `https://your-app.railway.app/innomatics`
- **API Documentation**: `https://your-app.railway.app/docs`
- **Health Check**: `https://your-app.railway.app/health`

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Installation
```bash
# Clone the repository
git clone https://github.com/your-username/ai-resume-checker.git
cd ai-resume-checker/backend

# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn simple_main:app --host 0.0.0.0 --port 8000
```

### Access the Application
Open your browser and navigate to:
- **All-in-One Interface**: http://localhost:8000/all-in-one
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📁 Project Structure
```
ai-resume-checker/
├── backend/
│   ├── simple_main.py          # Main FastAPI application
│   ├── all-in-one.html         # Unified web interface
│   ├── requirements.txt        # Python dependencies
│   ├── Procfile               # Deployment configuration
│   ├── railway.toml           # Railway deployment settings
│   └── static/
│       └── all-in-one-functions.js  # Additional JavaScript
├── DEPLOYMENT_GUIDE.md        # Comprehensive deployment guide
├── README.md                  # This file
└── LICENSE                    # MIT License
```

## 🎨 Interface Features

### Modern UI/UX Design
- **Responsive Layout** - Works on all devices
- **Beautiful Gradients** - Purple/blue theme
- **Interactive Elements** - Hover effects and animations
- **Icon-Rich Interface** - Font Awesome icons
- **Color-Coded Feedback** - Visual status indicators

### Tab-Based Navigation
1. **Dashboard** - Statistics and activity feed
2. **Resume Checker** - AI analysis with file uploads
3. **Job Management** - Create and manage positions
4. **Bulk Processing** - Handle multiple resumes
5. **Innomatics Portal** - Placement team features
6. **Analytics** - Performance metrics and charts
7. **API Testing** - Interactive endpoint testing

## 🔧 API Endpoints

### Core Endpoints
- `POST /analyze-resume` - Resume analysis with scoring
- `POST /jobs` - Create job postings
- `GET /jobs` - List all jobs
- `DELETE /jobs/{id}` - Delete job
- `GET /health` - System health check
- `GET /docs` - Interactive API documentation

### File Processing
- **Supported Formats**: PDF, DOCX, TXT
- **File Size Limit**: Configurable
- **Parsing Engine**: AI-powered extraction
- **Security**: Sanitized file handling

## 🌐 Deployment Options

### GitHub Pages (Static Demo - FREE)
1. **Enable GitHub Pages**:
   - Go to your repository Settings
   - Scroll to "Pages" section
   - Select "Deploy from a branch"
   - Choose "main" branch and "/ (root)" folder
   - Click "Save"
2. **Access Your Site**:
   - Your site will be available at `https://your-username.github.io/ai-resume-checker`
   - It may take a few minutes to deploy

### Free Hosting (Recommended for Full Application)
1. **Railway.app** - FREE with $5/month credit
2. **Render.com** - FREE tier available
3. **Vercel** - FREE for personal projects

### Professional Hosting
1. **DigitalOcean App Platform** - $5/month
2. **AWS/Azure/GCP** - $10-50/month

### Deployment Steps (Railway)
```bash
# 1. Push to GitHub
git add .
git commit -m "Initial commit"
git push origin main

# 2. Deploy on Railway
# Go to railway.app → Deploy from GitHub → Select repository
```

## 📈 Performance & Scalability

### System Capabilities
- **Concurrent Users**: Handles multiple simultaneous users
- **File Processing**: Real-time resume analysis
- **Bulk Operations**: Process hundreds of resumes
- **Response Time**: < 1 second for API calls
- **Scalability**: Auto-scales with demand

### Resource Usage
- **Memory**: Lightweight footprint
- **CPU**: Efficient processing
- **Storage**: Minimal requirements
- **Bandwidth**: Optimized transfers

## 🔒 Security Features

### Data Protection
- **File Sanitization** - Secure file handling
- **Input Validation** - Prevents injection attacks
- **Error Handling** - Graceful failure management
- **HTTPS Support** - Automatic with hosting providers

### Privacy
- **No Data Storage** - Files processed in memory
- **No Tracking** - Respect user privacy
- **Secure APIs** - Protected endpoints
- **Compliance** - Follows best practices

## 🎯 Use Cases

### Recruitment Teams
- **Automated Screening** - Save 80% of manual work
- **Consistent Evaluation** - Standardized scoring
- **Quick Results** - Instant feedback
- **Multi-Location** - Centralized management

### Educational Institutions
- **Student Placement** - Career guidance
- **Skill Assessment** - Learning progress
- **Batch Processing** - Class evaluations
- **Performance Tracking** - Analytics dashboard

### HR Departments
- **Resume Filtering** - Find best candidates
- **Job Matching** - Position alignment
- **Bulk Processing** - High-volume hiring
- **Reporting** - Data-driven decisions

## 📊 Analytics & Reporting

### Performance Metrics
- **Match Scores** - 0-100% relevance rating
- **Skill Distribution** - Technical competency
- **Experience Analysis** - Career progression
- **Processing Times** - System performance

### Data Visualization
- **Charts & Graphs** - Interactive displays
- **Trend Analysis** - Historical data
- **Comparative Metrics** - Benchmarking
- **Export Capabilities** - Report generation

## 🛠️ Technical Architecture

### Backend Stack
- **FastAPI** - High-performance Python framework
- **Uvicorn** - ASGI server
- **Python** - Core programming language
- **RESTful APIs** - Standardized communication

### Frontend Technologies
- **HTML5** - Modern markup
- **CSS3** - Styling and animations
- **JavaScript** - Interactive functionality
- **Fetch API** - Asynchronous requests

### Deployment Infrastructure
- **Cloud-Native** - Container-ready
- **Auto-Scaling** - Dynamic resource allocation
- **Load Balancing** - Traffic distribution
- **Health Monitoring** - System status checks

## 🤝 Contributing

### How to Contribute
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a pull request

### Development Guidelines
- Follow PEP 8 coding standards
- Write clear commit messages
- Include documentation updates
- Test all functionality

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **FastAPI Community** - Excellent framework
- **Open Source Libraries** - Essential dependencies
- **Innomatics Research Labs** - Inspiration for multi-location features
- **AI/ML Community** - Foundation for resume analysis

## 📞 Support

### Documentation
- [Deployment Guide](DEPLOYMENT_GUIDE.md)
- [API Documentation](http://localhost:8000/docs)
- [Health Monitoring](http://localhost:8000/health)

### Issues & Bugs
Please report any issues on the GitHub Issues page.

### Feature Requests
Suggestions and feature requests are welcome!

---

## 🚀 Ready to Deploy Your Own Instance?

### Deploy in 5 Minutes with Railway:
1. Click "Deploy to Railway" button
2. Connect your GitHub account
3. Select this repository
4. Click "Deploy"
5. Your instance will be live in minutes!

[![Deploy on Railway](https://railway.app/button.svg)](https://railway.app/new/template?template=https%3A%2F%2Fgithub.com%2Fyour-username%2Fai-resume-checker)

---

## 🌟 Made with ❤️ for Recruitment Teams Worldwide