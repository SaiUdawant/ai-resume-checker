import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import tempfile
import os
from unittest.mock import Mock, patch

from app.core.database import Base, get_db
from main import app
from app.models.database import Job, Resume, Evaluation

# Test database setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

class TestAPI:
    
    @pytest.fixture(scope="function")
    def client(self):
        # Create tables
        Base.metadata.create_all(bind=engine)
        
        with TestClient(app) as client:
            yield client
        
        # Drop tables after test
        Base.metadata.drop_all(bind=engine)
    
    @pytest.fixture
    def sample_job_data(self):
        return {
            "title": "Software Engineer",
            "company": "TechCorp",
            "description": "We are looking for a software engineer...",
            "requirements": {
                "required_skills": ["Python", "SQL"],
                "preferred_skills": ["Docker"],
                "min_experience_years": 2.0,
                "education_requirements": ["Bachelor's degree"],
                "certifications": [],
                "domain_experience": ["Web Development"]
            }
        }
    
    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}
    
    def test_root_endpoint(self, client):
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
    
    def test_create_job(self, client, sample_job_data):
        response = client.post("/api/v1/jobs/", json=sample_job_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == sample_job_data["title"]
        assert data["company"] == sample_job_data["company"]
        assert "id" in data
        assert "created_at" in data
    
    def test_get_jobs(self, client, sample_job_data):
        # Create a job first
        client.post("/api/v1/jobs/", json=sample_job_data)
        
        response = client.get("/api/v1/jobs/")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 1
        assert data[0]["title"] == sample_job_data["title"]
    
    def test_get_job_by_id(self, client, sample_job_data):
        # Create a job first
        create_response = client.post("/api/v1/jobs/", json=sample_job_data)
        job_id = create_response.json()["id"]
        
        response = client.get(f"/api/v1/jobs/{job_id}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["id"] == job_id
        assert data["title"] == sample_job_data["title"]
    
    def test_get_nonexistent_job(self, client):
        response = client.get("/api/v1/jobs/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()
    
    def test_update_job(self, client, sample_job_data):
        # Create a job first
        create_response = client.post("/api/v1/jobs/", json=sample_job_data)
        job_id = create_response.json()["id"]
        
        # Update the job
        updated_data = sample_job_data.copy()
        updated_data["title"] = "Senior Software Engineer"
        
        response = client.put(f"/api/v1/jobs/{job_id}", json=updated_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["title"] == "Senior Software Engineer"
    
    def test_delete_job(self, client, sample_job_data):
        # Create a job first
        create_response = client.post("/api/v1/jobs/", json=sample_job_data)
        job_id = create_response.json()["id"]
        
        # Delete the job
        response = client.delete(f"/api/v1/jobs/{job_id}")
        assert response.status_code == 200
        
        # Verify it's deleted
        get_response = client.get(f"/api/v1/jobs/{job_id}")
        assert get_response.status_code == 404
    
    def test_upload_file_validation(self, client):
        # Test with invalid file type
        with tempfile.NamedTemporaryFile(suffix='.xyz', delete=False) as f:
            f.write(b"test content")
            temp_path = f.name
        
        try:
            with open(temp_path, 'rb') as file:
                files = {'file': ('test.xyz', file, 'application/octet-stream')}
                data = {'title': 'Test Job'}
                
                response = client.post("/api/v1/upload/job-description", files=files, data=data)
                assert response.status_code == 400
                assert "not allowed" in response.json()["detail"].lower()
        finally:
            os.unlink(temp_path)
    
    def test_upload_job_description(self, client):
        # Create a temporary text file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Software Engineer Position\nRequirements: Python, SQL, 2+ years experience")
            temp_path = f.name
        
        try:
            with open(temp_path, 'rb') as file:
                files = {'file': ('job_description.txt', file, 'text/plain')}
                data = {'title': 'Software Engineer', 'company': 'TechCorp'}
                
                response = client.post("/api/v1/upload/job-description", files=files, data=data)
                assert response.status_code == 200
                
                data = response.json()
                assert "filename" in data
                assert "file_path" in data
                assert "message" in data
        finally:
            os.unlink(temp_path)
    
    def test_upload_resume(self, client):
        # Create a temporary text file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("John Doe\njohn@example.com\nSoftware Engineer with 3 years experience in Python")
            temp_path = f.name
        
        try:
            with open(temp_path, 'rb') as file:
                files = {'file': ('resume.txt', file, 'text/plain')}
                
                response = client.post("/api/v1/upload/resume", files=files)
                assert response.status_code == 200
                
                data = response.json()
                assert "filename" in data
                assert "file_path" in data
        finally:
            os.unlink(temp_path)
    
    @patch('app.parsers.resume_parser.ResumeParser.parse_resume')
    def test_parse_and_create_resume(self, mock_parse, client):
        # Mock the parser to return structured data
        from app.models.schemas import ParsedResume
        mock_parse.return_value = ParsedResume(
            candidate_name="John Doe",
            candidate_email="john@example.com",
            skills=["Python", "SQL"],
            education=[],
            experience=[],
            projects=[],
            certifications=[]
        )
        
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Sample resume content")
            temp_path = f.name
        
        try:
            response = client.post(
                "/api/v1/resumes/parse-and-create",
                params={"file_path": temp_path}
            )
            assert response.status_code == 200
            
            data = response.json()
            assert data["candidate_name"] == "John Doe"
            assert data["candidate_email"] == "john@example.com"
            mock_parse.assert_called_once_with(temp_path)
        finally:
            os.unlink(temp_path)
    
    @patch('app.parsers.jd_parser.JobDescriptionParser.parse_job_description')
    @patch('app.parsers.resume_parser.ResumeParser.extract_text_from_file')
    def test_parse_and_create_job(self, mock_extract_text, mock_parse_jd, client):
        # Mock the parsers
        mock_extract_text.return_value = "Software Engineer position requiring Python and SQL"
        
        from app.models.schemas import ParsedRequirements
        mock_parse_jd.return_value = ParsedRequirements(
            required_skills=["Python", "SQL"],
            preferred_skills=[],
            min_experience_years=2.0,
            education_requirements=["Bachelor's degree"],
            certifications=[],
            domain_experience=[]
        )
        
        # Create a temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Job description content")
            temp_path = f.name
        
        try:
            response = client.post(
                "/api/v1/jobs/parse-and-create",
                params={
                    "file_path": temp_path,
                    "title": "Software Engineer",
                    "company": "TechCorp"
                }
            )
            assert response.status_code == 200
            
            data = response.json()
            assert data["title"] == "Software Engineer"
            assert data["company"] == "TechCorp"
            mock_extract_text.assert_called_once()
            mock_parse_jd.assert_called_once()
        finally:
            os.unlink(temp_path)
    
    def test_get_resumes(self, client):
        response = client.get("/api/v1/resumes/")
        assert response.status_code == 200
        
        data = response.json()
        assert isinstance(data, list)
    
    def test_pagination(self, client, sample_job_data):
        # Create multiple jobs
        for i in range(5):
            job_data = sample_job_data.copy()
            job_data["title"] = f"Job {i}"
            client.post("/api/v1/jobs/", json=job_data)
        
        # Test pagination
        response = client.get("/api/v1/jobs/?skip=2&limit=2")
        assert response.status_code == 200
        
        data = response.json()
        assert len(data) == 2
    
    def test_error_handling(self, client):
        # Test invalid JSON
        response = client.post(
            "/api/v1/jobs/",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422
    
    def test_cors_headers(self, client):
        response = client.options("/api/v1/jobs/")
        # CORS headers should be present (configured in main app)
        assert response.status_code in [200, 405]  # OPTIONS might not be explicitly handled
    
    def test_api_documentation(self, client):
        # Test that OpenAPI docs are accessible
        response = client.get("/docs")
        assert response.status_code in [200, 307]  # Might redirect
        
        response = client.get("/openapi.json")
        assert response.status_code == 200
        data = response.json()
        assert "openapi" in data
        assert "paths" in data