from typing import List, Optional
import logging
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.database import Resume
from app.models.schemas import ResumeCreate, ResumeResponse, ParsedResume
from app.parsers.resume_parser import ResumeParser
from app.utils.file_utils import get_file_info

logger = logging.getLogger(__name__)

router = APIRouter()
resume_parser = ResumeParser()

@router.post("/", response_model=ResumeResponse)
async def create_resume(
    resume_data: ResumeCreate,
    db: Session = Depends(get_db)
):
    """Create a new resume from parsed data."""
    try:
        # Create resume in database
        db_resume = Resume(
            filename=resume_data.filename,
            file_path=resume_data.file_path,
            candidate_name=resume_data.candidate_name,
            candidate_email=resume_data.candidate_email,
            parsed_data=resume_data.parsed_data.dict()
        )
        
        db.add(db_resume)
        db.commit()
        db.refresh(db_resume)
        
        logger.info(f"Created resume with ID: {db_resume.id}")
        return db_resume
        
    except Exception as e:
        logger.error(f"Error creating resume: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/parse-and-create", response_model=ResumeResponse)
async def parse_and_create_resume(
    file_path: str,
    db: Session = Depends(get_db)
):
    """Parse a resume file and create a resume record."""
    try:
        # Check if file exists
        file_path_obj = Path(file_path)
        if not file_path_obj.exists():
            raise HTTPException(status_code=404, detail="Resume file not found")
        
        # Parse the resume
        parsed_resume = resume_parser.parse_resume(str(file_path_obj))
        
        # Create resume record
        db_resume = Resume(
            filename=file_path_obj.name,
            file_path=str(file_path_obj),
            candidate_name=parsed_resume.candidate_name,
            candidate_email=parsed_resume.candidate_email,
            parsed_data=parsed_resume.dict()
        )
        
        db.add(db_resume)
        db.commit()
        db.refresh(db_resume)
        
        logger.info(f"Parsed and created resume with ID: {db_resume.id}")
        return db_resume
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error parsing and creating resume: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch-parse", response_model=List[ResumeResponse])
async def batch_parse_resumes(
    file_paths: List[str],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Parse multiple resume files in batch."""
    try:
        results = []
        
        for file_path in file_paths:
            try:
                file_path_obj = Path(file_path)
                if not file_path_obj.exists():
                    logger.warning(f"Resume file not found: {file_path}")
                    continue
                
                # Parse the resume
                parsed_resume = resume_parser.parse_resume(str(file_path_obj))
                
                # Create resume record
                db_resume = Resume(
                    filename=file_path_obj.name,
                    file_path=str(file_path_obj),
                    candidate_name=parsed_resume.candidate_name,
                    candidate_email=parsed_resume.candidate_email,
                    parsed_data=parsed_resume.dict()
                )
                
                db.add(db_resume)
                results.append(db_resume)
                
            except Exception as e:
                logger.error(f"Error parsing resume {file_path}: {str(e)}")
                continue
        
        # Commit all successful parses
        db.commit()
        
        # Refresh all objects
        for resume in results:
            db.refresh(resume)
        
        logger.info(f"Batch parsed {len(results)} resumes")
        return results
        
    except Exception as e:
        logger.error(f"Error in batch parse: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/", response_model=List[ResumeResponse])
async def get_resumes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all resumes with pagination."""
    try:
        resumes = db.query(Resume).offset(skip).limit(limit).all()
        return resumes
    except Exception as e:
        logger.error(f"Error getting resumes: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(resume_id: int, db: Session = Depends(get_db)):
    """Get a specific resume by ID."""
    try:
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        return resume
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting resume {resume_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{resume_id}/parsed-data", response_model=ParsedResume)
async def get_resume_parsed_data(resume_id: int, db: Session = Depends(get_db)):
    """Get parsed data for a specific resume."""
    try:
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        return ParsedResume(**resume.parsed_data)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting resume parsed data {resume_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{resume_id}", response_model=ResumeResponse)
async def update_resume(
    resume_id: int,
    resume_update: ResumeCreate,
    db: Session = Depends(get_db)
):
    """Update a resume."""
    try:
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        resume.filename = resume_update.filename
        resume.file_path = resume_update.file_path
        resume.candidate_name = resume_update.candidate_name
        resume.candidate_email = resume_update.candidate_email
        resume.parsed_data = resume_update.parsed_data.dict()
        
        db.commit()
        db.refresh(resume)
        
        logger.info(f"Updated resume with ID: {resume_id}")
        return resume
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating resume {resume_id}: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{resume_id}")
async def delete_resume(resume_id: int, db: Session = Depends(get_db)):
    """Delete a resume."""
    try:
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        db.delete(resume)
        db.commit()
        
        logger.info(f"Deleted resume with ID: {resume_id}")
        return {"message": f"Resume {resume_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting resume {resume_id}: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{resume_id}/reparse")
async def reparse_resume(resume_id: int, db: Session = Depends(get_db)):
    """Reparse a resume from its file."""
    try:
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        # Check if file exists
        file_path = Path(resume.file_path)
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Resume file not found on disk")
        
        # Reparse the resume
        parsed_resume = resume_parser.parse_resume(str(file_path))
        
        # Update resume data
        resume.candidate_name = parsed_resume.candidate_name
        resume.candidate_email = parsed_resume.candidate_email
        resume.parsed_data = parsed_resume.dict()
        
        db.commit()
        db.refresh(resume)
        
        logger.info(f"Reparsed resume {resume_id}")
        return {"message": "Resume reparsed successfully", "parsed_data": parsed_resume}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reparsing resume {resume_id}: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search/by-name/{name}")
async def search_resumes_by_name(
    name: str,
    db: Session = Depends(get_db)
):
    """Search resumes by candidate name."""
    try:
        resumes = db.query(Resume).filter(
            Resume.candidate_name.ilike(f"%{name}%")
        ).all()
        return resumes
    except Exception as e:
        logger.error(f"Error searching resumes by name {name}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/search/by-email/{email}")
async def search_resumes_by_email(
    email: str,
    db: Session = Depends(get_db)
):
    """Search resumes by candidate email."""
    try:
        resumes = db.query(Resume).filter(
            Resume.candidate_email.ilike(f"%{email}%")
        ).all()
        return resumes
    except Exception as e:
        logger.error(f"Error searching resumes by email {email}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))