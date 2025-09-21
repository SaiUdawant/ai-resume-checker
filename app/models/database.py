from sqlalchemy import Column, Integer, String, Text, Float, DateTime, Boolean, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Job(Base):
    __tablename__ = "jobs"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    company = Column(String)
    description = Column(Text, nullable=False)
    requirements = Column(JSON)  # Structured requirements
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    evaluations = relationship("Evaluation", back_populates="job")

class Resume(Base):
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    candidate_name = Column(String)
    candidate_email = Column(String)
    parsed_data = Column(JSON)  # Structured resume data
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    evaluations = relationship("Evaluation", back_populates="resume")

class Evaluation(Base):
    __tablename__ = "evaluations"
    
    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    
    # Scores
    overall_score = Column(Float, nullable=False)
    skills_score = Column(Float)
    experience_score = Column(Float)
    education_score = Column(Float)
    projects_score = Column(Float)
    certifications_score = Column(Float)
    
    # Categorization
    verdict = Column(String)  # High, Medium, Low
    
    # Analysis
    matched_skills = Column(JSON)
    missing_skills = Column(JSON)
    feedback = Column(Text)
    suggestions = Column(JSON)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    job = relationship("Job", back_populates="evaluations")
    resume = relationship("Resume", back_populates="evaluations")

class Skill(Base):
    __tablename__ = "skills"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    canonical_name = Column(String, nullable=False)  # Normalized name
    category = Column(String)  # Technical, Soft, Domain, etc.
    synonyms = Column(JSON)  # List of alternative names
    created_at = Column(DateTime(timezone=True), server_default=func.now())