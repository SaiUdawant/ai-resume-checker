from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/resume_checker"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379"
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Resume Relevance Checker"
    
    # File storage
    UPLOAD_DIR: str = "uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: set = {".pdf", ".docx", ".txt"}
    
    # AI/ML
    OPENAI_API_KEY: Optional[str] = None
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    SIMILARITY_THRESHOLD: float = 0.7
    
    # Scoring weights
    SKILLS_WEIGHT: float = 0.40
    EXPERIENCE_WEIGHT: float = 0.25
    EDUCATION_WEIGHT: float = 0.15
    PROJECTS_WEIGHT: float = 0.10
    CERTIFICATIONS_WEIGHT: float = 0.10
    
    # Score thresholds
    HIGH_SCORE_THRESHOLD: float = 75.0
    MEDIUM_SCORE_THRESHOLD: float = 50.0
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        env_file = ".env"

settings = Settings()