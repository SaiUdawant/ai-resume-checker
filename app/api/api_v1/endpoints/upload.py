import os
import shutil
from pathlib import Path
from typing import List, Optional
import uuid
import logging

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.config import settings
from app.models.schemas import FileUploadResponse
from app.utils.file_utils import validate_file, save_uploaded_file

logger = logging.getLogger(__name__)

router = APIRouter()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

@router.post("/job-description", response_model=FileUploadResponse)
async def upload_job_description(
    file: UploadFile = File(...),
    title: str = Form(...),
    company: Optional[str] = Form(None),
    db: Session = Depends(get_db)
):
    """Upload and parse a job description file."""
    try:
        # Validate file
        validate_file(file)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix
        unique_filename = f"jd_{file_id}{file_extension}"
        
        # Save file
        file_path = await save_uploaded_file(file, unique_filename)
        
        return FileUploadResponse(
            filename=unique_filename,
            file_path=str(file_path),
            file_size=file.size or 0,
            message="Job description uploaded successfully"
        )
        
    except Exception as e:
        logger.error(f"Error uploading job description: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/resume", response_model=FileUploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a single resume file."""
    try:
        # Validate file
        validate_file(file)
        
        # Generate unique filename
        file_id = str(uuid.uuid4())
        file_extension = Path(file.filename).suffix
        unique_filename = f"resume_{file_id}{file_extension}"
        
        # Save file
        file_path = await save_uploaded_file(file, unique_filename)
        
        return FileUploadResponse(
            filename=unique_filename,
            file_path=str(file_path),
            file_size=file.size or 0,
            message="Resume uploaded successfully"
        )
        
    except Exception as e:
        logger.error(f"Error uploading resume: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/resumes/batch", response_model=List[FileUploadResponse])
async def upload_multiple_resumes(
    files: List[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """Upload multiple resume files."""
    try:
        if len(files) > 20:  # Limit batch size
            raise HTTPException(status_code=400, detail="Maximum 20 files allowed per batch")
        
        results = []
        
        for file in files:
            try:
                # Validate file
                validate_file(file)
                
                # Generate unique filename
                file_id = str(uuid.uuid4())
                file_extension = Path(file.filename).suffix
                unique_filename = f"resume_{file_id}{file_extension}"
                
                # Save file
                file_path = await save_uploaded_file(file, unique_filename)
                
                results.append(FileUploadResponse(
                    filename=unique_filename,
                    file_path=str(file_path),
                    file_size=file.size or 0,
                    message="Resume uploaded successfully"
                ))
                
            except Exception as e:
                logger.error(f"Error uploading file {file.filename}: {str(e)}")
                results.append(FileUploadResponse(
                    filename=file.filename or "unknown",
                    file_path="",
                    file_size=0,
                    message=f"Upload failed: {str(e)}"
                ))
        
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in batch upload: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/file/{filename}")
async def delete_uploaded_file(filename: str):
    """Delete an uploaded file."""
    try:
        file_path = Path(settings.UPLOAD_DIR) / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        file_path.unlink()
        
        return {"message": f"File {filename} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting file {filename}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/files")
async def list_uploaded_files():
    """List all uploaded files."""
    try:
        upload_path = Path(settings.UPLOAD_DIR)
        
        if not upload_path.exists():
            return {"files": []}
        
        files = []
        for file_path in upload_path.iterdir():
            if file_path.is_file():
                stat = file_path.stat()
                files.append({
                    "filename": file_path.name,
                    "size": stat.st_size,
                    "created": stat.st_ctime,
                    "type": "job_description" if file_path.name.startswith("jd_") else "resume"
                })
        
        return {"files": files}
        
    except Exception as e:
        logger.error(f"Error listing files: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))