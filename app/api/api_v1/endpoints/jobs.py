from typing import List, Optional
import logging
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.database import Job
from app.models.schemas import JobCreate, JobResponse, ParsedRequirements
from app.parsers.jd_parser import JobDescriptionParser
from app.parsers.resume_parser import ResumeParser
from app.utils.file_utils import get_file_info

logger = logging.getLogger(__name__)

router = APIRouter()
jd_parser = JobDescriptionParser()

@router.post("/", response_model=JobResponse)
async def create_job(
    job_data: JobCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Create a new job from parsed job description."""
    try:
        # Create job in database
        db_job = Job(
            title=job_data.title,
            company=job_data.company,
            description=job_data.description,
            requirements=job_data.requirements.dict()
        )
        
        db.add(db_job)
        db.commit()
        db.refresh(db_job)
        
        logger.info(f"Created job with ID: {db_job.id}")
        return db_job
        
    except Exception as e:
        logger.error(f"Error creating job: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/parse-and-create", response_model=JobResponse)
async def parse_and_create_job(
    file_path: str,
    title: str,
    company: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Parse a job description file and create a job."""
    try:
        # Check if file exists
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise HTTPException(status_code=404, detail="Job description file not found")
        
        # Parse the job description
        jd_text = ""
        if file_path_obj.suffix.lower() == '.txt':
            with open(file_path_obj, 'r', encoding='utf-8') as f:
                jd_text = f.read()
        else:
            # Use resume parser for PDF/DOCX (it has the same text extraction logic)
            resume_parser = ResumeParser()
            jd_text = resume_parser.extract_text_from_file(str(file_path_obj))
        
        # Parse requirements
        requirements = jd_parser.parse_job_description(jd_text)
        
        # Create job
        job_create = JobCreate(
            title=title,
            company=company,
            description=jd_text,
            requirements=requirements
        )
        
        # Create job in database
        db_job = Job(
            title=job_create.title,
            company=job_create.company,
            description=job_create.description,
            requirements=job_create.requirements.dict()
        )
        
        db.add(db_job)
        db.commit()
        db.refresh(db_job)
        
        logger.info(f"Parsed and created job with ID: {db_job.id}")
        return db_job
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error parsing and creating job: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=List[JobResponse])
async def get_jobs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all jobs with pagination."""
    try:
        jobs = db.query(Job).offset(skip).limit(limit).all()
        return jobs
    except Exception as e:
        logger.error(f"Error getting jobs: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{job_id}", response_model=JobResponse)
async def get_job(job_id: int, db: Session = Depends(get_db)):
    """Get a specific job by ID."""
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        return job
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: int,
    job_update: JobCreate,
    db: Session = Depends(get_db)
):
    """Update a job."""
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        job.title = job_update.title
        job.company = job_update.company
        job.description = job_update.description
        job.requirements = job_update.requirements.dict()
        
        db.commit()
        db.refresh(job)
        
        logger.info(f"Updated job with ID: {job_id}")
        return job
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating job {job_id}: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{job_id}")
async def delete_job(job_id: int, db: Session = Depends(get_db)):
    """Delete a job."""
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        db.delete(job)
        db.commit()
        
        logger.info(f"Deleted job with ID: {job_id}")
        return {"message": f"Job {job_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting job {job_id}: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{job_id}/requirements", response_model=ParsedRequirements)
async def get_job_requirements(job_id: int, db: Session = Depends(get_db)):
    """Get parsed requirements for a specific job."""
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        return ParsedRequirements(**job.requirements)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting job requirements {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{job_id}/reparse")
async def reparse_job_requirements(job_id: int, db: Session = Depends(get_db)):
    """Reparse job requirements from description."""
    try:
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Reparse the description
        requirements = jd_parser.parse_job_description(job.description)
        
        # Update job requirements
        job.requirements = requirements.dict()
        db.commit()
        db.refresh(job)
        
        logger.info(f"Reparsed requirements for job {job_id}")
        return {"message": "Job requirements reparsed successfully", "requirements": requirements}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reparsing job {job_id}: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))