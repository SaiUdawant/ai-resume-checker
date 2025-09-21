# Resume Relevance Checker - Backend

A FastAPI-based backend service that provides AI-powered resume analysis and job matching capabilities.

## Features

- **Resume Parsing**: Extract structured data from PDF, DOCX, and TXT resume files
- **Job Description Analysis**: Parse job descriptions to identify requirements and skills
- **Intelligent Scoring**: Hybrid scoring system combining rule-based and semantic matching
- **Comprehensive Feedback**: AI-generated personalized feedback and improvement suggestions
- **RESTful API**: Complete API for integration with frontend applications
- **Database Integration**: PostgreSQL for structured data storage
- **File Management**: Secure file upload and storage system

## Architecture

```
backend/
├── app/
│   ├── api/              # API endpoints
│   ├── core/             # Core configuration and database
│   ├── models/           # Database models and schemas
│   ├── parsers/          # Resume and JD parsing modules
│   ├── scoring/          # Scoring engine
│   └── utils/            # Utility functions
├── tests/                # Unit tests
├── requirements.txt      # Python dependencies
├── Dockerfile           # Docker configuration
└── main.py              # Application entry point
```

## Installation

### Prerequisites

- Python 3.11+
- PostgreSQL 12+
- Redis (optional, for caching)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   ```

4. **Set environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

6. **Start the server**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

## Environment Variables

```env
# Database
DATABASE_URL=postgresql://postgres:password@localhost:5432/resume_checker

# Redis (optional)
REDIS_URL=redis://localhost:6379

# API Configuration
API_V1_STR=/api/v1
PROJECT_NAME=Resume Relevance Checker

# File Storage
UPLOAD_DIR=uploads
MAX_FILE_SIZE=10485760  # 10MB
ALLOWED_EXTENSIONS=.pdf,.docx,.txt

# AI/ML Configuration
OPENAI_API_KEY=your-openai-api-key  # Optional, for enhanced feedback
EMBEDDING_MODEL=all-MiniLM-L6-v2
SIMILARITY_THRESHOLD=0.7

# Scoring Weights
SKILLS_WEIGHT=0.40
EXPERIENCE_WEIGHT=0.25
EDUCATION_WEIGHT=0.15
PROJECTS_WEIGHT=0.10
CERTIFICATIONS_WEIGHT=0.10

# Score Thresholds
HIGH_SCORE_THRESHOLD=75.0
MEDIUM_SCORE_THRESHOLD=50.0

# Security
SECRET_KEY=your-secret-key-change-this-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## API Documentation

Once the server is running, visit:
- **Interactive API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

#### Upload
- `POST /upload/job-description` - Upload job description file
- `POST /upload/resume` - Upload single resume
- `POST /upload/resumes/batch` - Upload multiple resumes

#### Jobs
- `GET /jobs` - List all jobs
- `POST /jobs/parse-and-create` - Parse JD file and create job
- `GET /jobs/{job_id}` - Get job details
- `DELETE /jobs/{job_id}` - Delete job

#### Resumes
- `GET /resumes` - List all resumes
- `POST /resumes/parse-and-create` - Parse resume file
- `POST /resumes/batch-parse` - Parse multiple resumes
- `GET /resumes/{resume_id}` - Get resume details

#### Evaluations
- `POST /evaluations/evaluate` - Evaluate single resume
- `POST /evaluations/batch-evaluate` - Evaluate multiple resumes
- `GET /evaluations/job/{job_id}` - Get evaluations for job
- `GET /evaluations/{evaluation_id}/detailed-feedback` - Get detailed feedback

## Docker Deployment

### Build and Run

```bash
# Build the image
docker build -t resume-checker-backend .

# Run the container
docker run -p 8000:8000 \
  -e DATABASE_URL=postgresql://postgres:password@host.docker.internal:5432/resume_checker \
  resume-checker-backend
```

### Using Docker Compose

From the project root:

```bash
docker-compose up -d
```

## Testing

Run the test suite:

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

## Performance Optimization

### Caching
- Redis for caching parsed resumes and job requirements
- FAISS for fast similarity search of skills
- Database query optimization with proper indexing

### Asynchronous Processing
- Background tasks for batch processing
- Celery integration for heavy computational tasks

### Monitoring
- Health check endpoint: `GET /health`
- Logging configuration for production monitoring
- Metrics collection (optional)

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Troubleshooting

### Common Issues

1. **spaCy model not found**
   ```bash
   python -m spacy download en_core_web_sm
   ```

2. **Database connection error**
   - Check PostgreSQL is running
   - Verify DATABASE_URL in environment variables
   - Ensure database exists

3. **File upload errors**
   - Check UPLOAD_DIR permissions
   - Verify MAX_FILE_SIZE setting
   - Ensure allowed file extensions

4. **Out of memory errors**
   - Reduce batch size for processing
   - Optimize embedding model selection
   - Consider using smaller models for development

### Logs

Check application logs:
```bash
tail -f logs/app.log
```

## License

MIT License - see LICENSE file for details