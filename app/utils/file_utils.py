import os
import aiofiles
from pathlib import Path
from typing import List
import logging

from fastapi import UploadFile, HTTPException

from app.core.config import settings

logger = logging.getLogger(__name__)

def validate_file(file: UploadFile) -> None:
    """Validate uploaded file."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
    
    # Check file extension
    file_extension = Path(file.filename).suffix.lower()
    if file_extension not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400, 
            detail=f"File type {file_extension} not allowed. Allowed types: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )
    
    # Check file size
    if file.size and file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400, 
            detail=f"File size {file.size} exceeds maximum allowed size {settings.MAX_FILE_SIZE}"
        )

async def save_uploaded_file(file: UploadFile, filename: str) -> Path:
    """Save uploaded file to disk."""
    upload_path = Path(settings.UPLOAD_DIR)
    upload_path.mkdir(exist_ok=True)
    
    file_path = upload_path / filename
    
    try:
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        logger.info(f"File saved: {file_path}")
        return file_path
        
    except Exception as e:
        logger.error(f"Error saving file {filename}: {str(e)}")
        # Clean up partial file if it exists
        if file_path.exists():
            file_path.unlink()
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

def get_file_info(file_path: Path) -> dict:
    """Get file information."""
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    stat = file_path.stat()
    return {
        "filename": file_path.name,
        "path": str(file_path),
        "size": stat.st_size,
        "created": stat.st_ctime,
        "modified": stat.st_mtime,
        "extension": file_path.suffix.lower()
    }

def delete_file(file_path: Path) -> None:
    """Delete a file."""
    if file_path.exists():
        file_path.unlink()
        logger.info(f"File deleted: {file_path}")
    else:
        raise FileNotFoundError(f"File not found: {file_path}")

def list_files_in_directory(directory: Path, pattern: str = "*") -> List[dict]:
    """List files in a directory."""
    if not directory.exists():
        return []
    
    files = []
    for file_path in directory.glob(pattern):
        if file_path.is_file():
            try:
                files.append(get_file_info(file_path))
            except Exception as e:
                logger.warning(f"Error getting info for file {file_path}: {str(e)}")
    
    return files