import pytest
from app.parsers.jd_parser import JobDescriptionParser
from app.models.schemas import ParsedRequirements

class TestJobDescriptionParser:
    
    @pytest.fixture
    def parser(self):
        return JobDescriptionParser()
    
    @pytest.fixture
    def sample_jd_text(self):
        return """
        Software Engineer Position
        
        We are seeking a talented Software Engineer to join our team.
        
        Required Skills:
        - Python programming
        - SQL database knowledge
        - Docker containerization
        - 3+ years of experience
        
        Preferred Skills:
        - Machine Learning experience
        - Kubernetes orchestration
        - AWS cloud platform
        
        Requirements:
        - Bachelor's degree in Computer Science or related field
        - 3-5 years of software development experience
        - Experience in fintech domain preferred
        
        Certifications:
        - AWS Certified Developer (preferred)
        - Docker Certified Associate
        """
    
    def test_parse_job_description(self, parser, sample_jd_text):
        result = parser.parse_job_description(sample_jd_text)
        
        assert isinstance(result, ParsedRequirements)
        assert len(result.required_skills) > 0
        assert len(result.preferred_skills) >= 0
        assert result.min_experience_years is not None
        assert len(result.education_requirements) >= 0
    
    def test_extract_required_skills(self, parser, sample_jd_text):
        skills = parser._extract_skills(sample_jd_text, skill_type='required')
        
        # Check for expected required skills
        skill_names = [skill.lower() for skill in skills]
        assert any('python' in skill for skill in skill_names)
        assert any('sql' in skill for skill in skill_names)
        assert any('docker' in skill for skill in skill_names)
    
    def test_extract_preferred_skills(self, parser, sample_jd_text):
        skills = parser._extract_skills(sample_jd_text, skill_type='preferred')
        
        # Check for expected preferred skills
        skill_names = [skill.lower() for skill in skills]
        assert any('machine learning' in skill or 'ml' in skill for skill in skill_names)
        assert any('aws' in skill for skill in skill_names)
    
    def test_extract_experience_years(self, parser, sample_jd_text):
        years = parser._extract_experience_years(sample_jd_text)
        
        assert years is not None
        assert years >= 3.0  # Should extract "3+ years" or "3-5 years"
    
    def test_extract_education_requirements(self, parser, sample_jd_text):
        education = parser._extract_education_requirements(sample_jd_text)
        
        assert len(education) > 0
        # Should find bachelor's degree requirement
        assert any('bachelor' in edu.lower() for edu in education)
    
    def test_extract_certifications(self, parser, sample_jd_text):
        certifications = parser._extract_certifications(sample_jd_text)
        
        assert len(certifications) > 0
        # Should find AWS and Docker certifications
        cert_text = ' '.join(certifications).lower()
        assert 'aws' in cert_text
        assert 'docker' in cert_text
    
    def test_extract_domain_experience(self, parser, sample_jd_text):
        domains = parser._extract_domain_experience(sample_jd_text)
        
        # Should extract fintech domain
        domain_text = ' '.join(domains).lower()
        assert 'fintech' in domain_text
    
    def test_looks_like_skill(self, parser):
        # Test valid skills
        assert parser._looks_like_skill("Python")
        assert parser._looks_like_skill("Machine Learning")
        assert parser._looks_like_skill("Node.js")
        assert parser._looks_like_skill("C++")
        
        # Test invalid skills
        assert not parser._looks_like_skill("the")
        assert not parser._looks_like_skill("and")
        assert not parser._looks_like_skill("experience")
        assert not parser._looks_like_skill("a")  # Too short
        assert not parser._looks_like_skill("this is a very long text that should not be considered a skill")  # Too long
    
    def test_normalize_skill_name(self, parser):
        # Test known normalizations
        assert parser._normalize_skill_name("nodejs") == "Node.js"
        assert parser._normalize_skill_name("reactjs") == "React"
        assert parser._normalize_skill_name("javascript") == "JavaScript"
        assert parser._normalize_skill_name("postgresql") == "PostgreSQL"
        assert parser._normalize_skill_name("aws") == "AWS"
        
        # Test unknown skill (should title case)
        assert parser._normalize_skill_name("unknown skill") == "Unknown Skill"
    
    def test_get_sections_by_keywords(self, parser):
        text = """
        Job Description
        
        Requirements:
        - Python programming
        - SQL knowledge
        
        Nice to have:
        - Docker experience
        
        Responsibilities:
        - Develop software
        - Write tests
        """
        
        # Test extracting requirements section
        sections = parser._get_sections_by_keywords(text, ['requirements', 'required'])
        assert len(sections) > 0
        
        # Should contain Python and SQL
        section_text = ' '.join(sections).lower()
        assert 'python' in section_text
        assert 'sql' in section_text
    
    def test_extract_experience_patterns(self, parser):
        test_cases = [
            ("3+ years of experience", 3.0),
            ("5-7 years experience", 5.0),
            ("minimum 2 years", 2.0),
            ("at least 4 years", 4.0),
            ("10+ years in software development", 10.0),
        ]
        
        for text, expected_min in test_cases:
            years = parser._extract_experience_years(text)
            assert years == expected_min, f"Failed for: {text}"
    
    def test_empty_job_description(self, parser):
        result = parser.parse_job_description("")
        
        assert isinstance(result, ParsedRequirements)
        assert len(result.required_skills) == 0
        assert len(result.preferred_skills) == 0
        assert result.min_experience_years is None
        assert len(result.education_requirements) == 0
        assert len(result.certifications) == 0
        assert len(result.domain_experience) == 0
    
    def test_minimal_job_description(self, parser):
        minimal_jd = "Software Engineer position requiring Python and SQL."
        result = parser.parse_job_description(minimal_jd)
        
        assert isinstance(result, ParsedRequirements)
        # Should at least extract Python and SQL
        skills = result.required_skills + result.preferred_skills
        skill_text = ' '.join(skills).lower()
        assert 'python' in skill_text
        assert 'sql' in skill_text
    
    def test_complex_job_description(self, parser):
        complex_jd = """
        Senior Full Stack Developer - Remote
        
        Company: TechStartup Inc.
        Location: Remote (US only)
        Salary: $120,000 - $150,000
        
        About the Role:
        We're looking for a senior full stack developer to lead our engineering team.
        
        Must Have:
        • 5+ years of experience in web development
        • Expert-level Python and Django
        • Strong JavaScript/TypeScript skills
        • Experience with React.js and Node.js
        • Database design with PostgreSQL
        • RESTful API development
        • Git version control
        
        Nice to Have:
        • AWS or GCP cloud experience
        • Docker and Kubernetes
        • GraphQL API development
        • Redis caching
        • Elasticsearch
        • Machine learning background
        
        Education:
        • Bachelor's or Master's in Computer Science, Engineering, or equivalent experience
        
        Industry Experience:
        • Healthcare or fintech experience preferred
        • Experience with HIPAA compliance is a plus
        
        Certifications:
        • AWS Solutions Architect certification preferred
        • Any relevant cloud certifications
        """
        
        result = parser.parse_job_description(complex_jd)
        
        # Should extract comprehensive requirements
        assert len(result.required_skills) >= 5
        assert len(result.preferred_skills) >= 3
        assert result.min_experience_years == 5.0
        assert len(result.education_requirements) >= 1
        assert len(result.domain_experience) >= 1
        assert len(result.certifications) >= 1
        
        # Verify specific skills are found
        all_skills = result.required_skills + result.preferred_skills
        skill_text = ' '.join(all_skills).lower()
        assert 'python' in skill_text
        assert 'javascript' in skill_text or 'typescript' in skill_text
        assert 'react' in skill_text
        assert 'postgresql' in skill_text or 'postgres' in skill_text
    
    def test_skill_extraction_edge_cases(self, parser):
        edge_case_text = """
        Requirements:
        - Experience with C++ and C#
        - Knowledge of .NET framework
        - Proficiency in Node.js
        - Understanding of AI/ML concepts
        - Familiarity with CI/CD pipelines
        """
        
        skills = parser._extract_skills(edge_case_text)
        skill_text = ' '.join(skills).lower()
        
        # Should handle special characters and formats
        assert 'c++' in skill_text or 'cpp' in skill_text
        assert 'c#' in skill_text or 'csharp' in skill_text
        assert '.net' in skill_text or 'dotnet' in skill_text
        assert 'node.js' in skill_text or 'nodejs' in skill_text