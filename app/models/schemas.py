from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from datetime import datetime
from enum import Enum

class VerdictEnum(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

# Resume schemas
class ResumeUpload(BaseModel):
    filename: str
    file_content: bytes

class ParsedEducation(BaseModel):
    degree: Optional[str] = None
    university: Optional[str] = None
    year: Optional[str] = None
    gpa: Optional[str] = None

class ParsedExperience(BaseModel):
    job_title: Optional[str] = None
    company: Optional[str] = None
    duration: Optional[str] = None
    years_of_experience: Optional[float] = None
    description: Optional[str] = None

class ParsedProject(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    technologies: List[str] = []

class ParsedResume(BaseModel):
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    education: List[ParsedEducation] = []
    experience: List[ParsedExperience] = []
    skills: List[str] = []
    projects: List[ParsedProject] = []
    certifications: List[str] = []
    total_experience_years: Optional[float] = None

class ResumeCreate(BaseModel):
    filename: str
    file_path: str
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    parsed_data: ParsedResume

class ResumeResponse(BaseModel):
    id: int
    filename: str
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True

# Job Description schemas
class ParsedRequirements(BaseModel):
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    min_experience_years: Optional[float] = None
    education_requirements: List[str] = []
    certifications: List[str] = []
    domain_experience: List[str] = []

class JobCreate(BaseModel):
    title: str
    company: Optional[str] = None
    description: str
    requirements: ParsedRequirements

class JobResponse(BaseModel):
    id: int
    title: str
    company: Optional[str] = None
    description: str
    requirements: Dict[str, Any]
    created_at: datetime
    
    class Config:
        from_attributes = True

# Evaluation schemas
class SkillMatch(BaseModel):
    skill: str
    score: float
    match_type: str  # exact, semantic, partial

class EvaluationCreate(BaseModel):
    job_id: int
    resume_id: int
    overall_score: float
    skills_score: float
    experience_score: float
    education_score: float
    projects_score: float
    certifications_score: float
    verdict: VerdictEnum
    matched_skills: List[SkillMatch]
    missing_skills: List[str]
    feedback: str
    suggestions: List[str]

class EvaluationResponse(BaseModel):
    id: int
    job_id: int
    resume_id: int
    overall_score: float
    skills_score: float
    experience_score: float
    education_score: float
    projects_score: float
    certifications_score: float
    verdict: str
    matched_skills: List[Dict[str, Any]]
    missing_skills: List[str]
    feedback: str
    suggestions: List[str]
    created_at: datetime
    
    # Include related data
    resume: Optional[ResumeResponse] = None
    
    class Config:
        from_attributes = True

# Batch processing
class BatchEvaluationRequest(BaseModel):
    job_id: int
    resume_ids: List[int]

class BatchEvaluationResponse(BaseModel):
    job_id: int
    total_resumes: int
    evaluations: List[EvaluationResponse]

# File upload
class FileUploadResponse(BaseModel):
    filename: str
    file_path: str
    file_size: int
    message: str