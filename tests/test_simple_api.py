"""
Simple API tests for the Resume Relevance Checker
Tests only the basic endpoints without complex ML dependencies
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add the backend directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from simple_main import app

client = TestClient(app)

def test_root_endpoint():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Resume Relevance Checker API"
    assert data["version"] == "1.0.0"
    assert data["status"] == "running"

def test_health_check():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "resume-relevance-checker"

def test_api_status():
    """Test the API status endpoint"""
    response = client.get("/api/v1/status")
    assert response.status_code == 200
    data = response.json()
    assert data["api_version"] == "v1"
    assert data["status"] == "active"
    assert "features" in data
    assert len(data["features"]) > 0

def test_jobs_endpoint():
    """Test the jobs listing endpoint"""
    response = client.get("/api/v1/jobs")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    if len(data) > 0:
        job = data[0]
        assert "id" in job
        assert "title" in job
        assert "company" in job
        assert "description" in job
        assert "requirements" in job

def test_resumes_endpoint():
    """Test the resumes listing endpoint"""
    response = client.get("/api/v1/resumes")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    if len(data) > 0:
        resume = data[0]
        assert "id" in resume
        assert "candidate_name" in resume
        assert "email" in resume
        assert "skills" in resume

def test_evaluations_endpoint():
    """Test the evaluations listing endpoint"""
    response = client.get("/api/v1/evaluations")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    if len(data) > 0:
        evaluation = data[0]
        assert "id" in evaluation
        assert "job_id" in evaluation
        assert "resume_id" in evaluation
        assert "overall_score" in evaluation
        assert "verdict" in evaluation

def test_upload_files_endpoint():
    """Test the upload files listing endpoint"""
    response = client.get("/api/v1/upload/files")
    assert response.status_code == 200
    data = response.json()
    assert "files" in data
    assert isinstance(data["files"], list)

def test_dashboard_endpoint():
    """Test that dashboard endpoint returns HTML"""
    response = client.get("/dashboard")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/html; charset=utf-8"

if __name__ == "__main__":
    pytest.main([__file__, "-v"])