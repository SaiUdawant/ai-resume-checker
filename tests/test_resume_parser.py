import pytest
from unittest.mock import Mock, patch
from pathlib import Path
import tempfile
import os

from app.parsers.resume_parser import ResumeParser
from app.models.schemas import ParsedResume, ParsedEducation, ParsedExperience

class TestResumeParser:
    
    @pytest.fixture
    def parser(self):
        return ResumeParser()
    
    @pytest.fixture
    def sample_resume_text(self):
        return """
        John Doe
        john.doe@email.com
        
        EDUCATION
        Bachelor of Science in Computer Science
        University of Technology, 2020
        
        EXPERIENCE
        Software Engineer at TechCorp
        2020 - Present
        • Developed web applications using Python and Django
        • Worked with PostgreSQL and Redis
        
        SKILLS
        Python, JavaScript, SQL, Django, React, Git
        
        PROJECTS
        E-commerce Platform
        Built a full-stack e-commerce application using Django and React
        Technologies: Python, JavaScript, PostgreSQL
        """
    
    def test_extract_name(self, parser, sample_resume_text):
        name = parser._extract_name(sample_resume_text)
        assert name == "John Doe"
    
    def test_extract_email(self, parser, sample_resume_text):
        email = parser._extract_email(sample_resume_text)
        assert email == "john.doe@email.com"
    
    def test_extract_skills(self, parser, sample_resume_text):
        skills = parser._extract_skills(sample_resume_text)
        expected_skills = ['Python', 'JavaScript', 'SQL', 'Django', 'React', 'Git']
        
        # Check if expected skills are found (case-insensitive)
        found_skills = [skill.lower() for skill in skills]
        for expected_skill in expected_skills:
            assert expected_skill.lower() in found_skills
    
    def test_extract_education(self, parser, sample_resume_text):
        education = parser._extract_education(sample_resume_text)
        assert len(education) >= 1
        
        # Check if degree and university information is extracted
        for edu in education:
            if edu.degree and 'bachelor' in edu.degree.lower():
                assert 'computer science' in edu.degree.lower()
                break
    
    def test_extract_experience(self, parser, sample_resume_text):
        experience = parser._extract_experience(sample_resume_text)
        assert len(experience) >= 1
        
        # Check if job title and company are extracted
        for exp in experience:
            if exp.job_title and 'software engineer' in exp.job_title.lower():
                assert 'techcorp' in (exp.company or '').lower()
                break
    
    def test_extract_projects(self, parser, sample_resume_text):
        projects = parser._extract_projects(sample_resume_text)
        assert len(projects) >= 1
        
        # Check if project title and technologies are extracted
        for project in projects:
            if project.title and 'e-commerce' in project.title.lower():
                assert len(project.technologies) > 0
                break
    
    def test_calculate_total_experience(self, parser):
        experiences = [
            ParsedExperience(job_title="Engineer", years_of_experience=2.0),
            ParsedExperience(job_title="Developer", years_of_experience=1.5),
        ]
        
        total = parser._calculate_total_experience(experiences)
        assert total == 3.5
    
    def test_calculate_years_from_duration(self, parser):
        # Test year range
        years = parser._calculate_years_from_duration(("2020", "2022"))
        assert years == 2.0
        
        # Test with "present"
        years = parser._calculate_years_from_duration(("2020", "present"))
        assert years is not None and years >= 0
    
    def test_parse_resume_integration(self, parser):
        # Create a temporary file with sample content
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("""
            Jane Smith
            jane.smith@example.com
            
            EDUCATION
            Master of Science in Data Science
            State University, 2019
            
            EXPERIENCE
            Data Scientist at DataCorp
            2019 - Present
            Analyzed large datasets using Python and SQL
            
            SKILLS
            Python, R, SQL, Machine Learning, TensorFlow
            
            PROJECTS
            Predictive Analytics Model
            Built ML model for customer churn prediction
            """)
            temp_path = f.name
        
        try:
            # Parse the resume
            parsed = parser.parse_resume(temp_path)
            
            # Assertions
            assert parsed.candidate_name == "Jane Smith"
            assert parsed.candidate_email == "jane.smith@example.com"
            assert len(parsed.skills) > 0
            assert any('python' in skill.lower() for skill in parsed.skills)
            assert len(parsed.education) > 0
            assert len(parsed.experience) > 0
            
        finally:
            # Clean up
            os.unlink(temp_path)
    
    def test_invalid_file_format(self, parser):
        with tempfile.NamedTemporaryFile(suffix='.xyz', delete=False) as f:
            temp_path = f.name
        
        try:
            with pytest.raises(ValueError, match="Unsupported file format"):
                parser.extract_text_from_file(temp_path)
        finally:
            os.unlink(temp_path)
    
    @patch('app.parsers.resume_parser.pdfplumber')
    def test_pdf_parsing_failure_fallback(self, mock_pdfplumber, parser):
        # Mock pdfplumber to fail
        mock_pdfplumber.open.side_effect = Exception("PDF parsing failed")
        
        # Create a temporary PDF file
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as f:
            temp_path = f.name
        
        try:
            # Should attempt fallback to PyPDF2
            with patch('app.parsers.resume_parser.PyPDF2') as mock_pypdf2:
                mock_reader = Mock()
                mock_page = Mock()
                mock_page.extract_text.return_value = "Sample text"
                mock_reader.pages = [mock_page]
                mock_pypdf2.PdfReader.return_value = mock_reader
                
                text = parser._extract_text_from_pdf(Path(temp_path))
                assert "Sample text" in text
        finally:
            os.unlink(temp_path)
    
    def test_find_section(self, parser):
        text = """
        PERSONAL INFO
        John Doe
        
        SKILLS
        Python, Java, JavaScript
        
        EXPERIENCE
        Software Engineer
        """
        
        skills_section = parser._find_section(text, ['skills'])
        assert skills_section is not None
        assert 'python' in skills_section.lower()
        
        # Test non-existent section
        non_existent = parser._find_section(text, ['nonexistent'])
        assert non_existent is None
    
    def test_normalize_skill_name(self, parser):
        # Test skill normalization
        assert parser.normalize_skills(['python', 'py']) == ['Python', 'Python']
        assert parser.normalize_skills(['javascript', 'js']) == ['Javascript', 'Javascript']
        assert parser.normalize_skills(['unknown skill']) == ['Unknown Skill']
    
    def test_empty_resume(self, parser):
        # Test with minimal content
        parsed = parser.parse_resume("nonexistent_file.txt")
        # Should handle gracefully without crashing