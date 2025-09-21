import pytest
from unittest.mock import Mock, patch
from app.scoring.resume_scorer import ResumeScorer, ScoreBreakdown
from app.models.schemas import ParsedResume, ParsedRequirements, ParsedEducation, ParsedExperience, ParsedProject, VerdictEnum
from app.utils.feature_extraction import FeatureExtractor

class TestResumeScorer:
    
    @pytest.fixture
    def mock_feature_extractor(self):
        mock_fe = Mock(spec=FeatureExtractor)
        
        # Mock skill similarity computation
        mock_fe.compute_skill_similarity.return_value = {
            'exact_matches': ['Python', 'SQL'],
            'semantic_matches': [
                {'skill1': 'Machine Learning', 'skill2': 'ML', 'similarity': 0.9, 'match_type': 'semantic'}
            ],
            'combined_score': 0.75,
            'missing_skills': ['Docker', 'Kubernetes']
        }
        
        # Mock experience matching
        mock_fe.compute_experience_match.return_value = {
            'score': 0.8,
            'status': 'meets',
            'gap': 0
        }
        
        # Mock education matching
        mock_fe.compute_education_match.return_value = {
            'score': 0.9,
            'status': 'meets_requirements'
        }
        
        # Mock project features
        mock_fe.extract_project_features.return_value = {
            'score': 0.7,
            'skill_diversity': 0.6,
            'complexity_score': 0.8,
            'unique_technologies': 5
        }
        
        return mock_fe
    
    @pytest.fixture
    def scorer(self, mock_feature_extractor):
        return ResumeScorer(mock_feature_extractor)
    
    @pytest.fixture
    def sample_resume(self):
        return ParsedResume(
            candidate_name="John Doe",
            candidate_email="john@example.com",
            education=[
                ParsedEducation(degree="Bachelor of Science in Computer Science", university="Tech University", year="2020")
            ],
            experience=[
                ParsedExperience(job_title="Software Engineer", company="TechCorp", years_of_experience=3.0)
            ],
            skills=["Python", "SQL", "Machine Learning", "Django"],
            projects=[
                ParsedProject(title="Web App", description="Built a web application", technologies=["Python", "Django"])
            ],
            certifications=["AWS Certified Developer"],
            total_experience_years=3.0
        )
    
    @pytest.fixture
    def sample_job_requirements(self):
        return ParsedRequirements(
            required_skills=["Python", "SQL", "Docker"],
            preferred_skills=["Machine Learning", "Kubernetes"],
            min_experience_years=2.0,
            education_requirements=["Bachelor's degree"],
            certifications=["AWS Certified Developer"],
            domain_experience=["Web Development"]
        )
    
    def test_score_resume_basic(self, scorer, sample_resume, sample_job_requirements):
        result = scorer.score_resume(sample_resume, sample_job_requirements)
        
        assert isinstance(result, ScoreBreakdown)
        assert 0 <= result.overall_score <= 100
        assert result.verdict in [VerdictEnum.HIGH, VerdictEnum.MEDIUM, VerdictEnum.LOW]
        assert len(result.matched_skills) >= 0
        assert isinstance(result.missing_skills, list)
    
    def test_score_skills(self, scorer, sample_resume, sample_job_requirements):
        result = scorer._score_skills(sample_resume.skills, sample_job_requirements)
        
        assert 'score' in result
        assert 0 <= result['score'] <= 1
        assert 'exact_matches' in result
        assert 'semantic_matches' in result
        assert 'missing_skills' in result
    
    def test_score_experience(self, scorer, sample_resume, sample_job_requirements):
        result = scorer._score_experience(sample_resume, sample_job_requirements)
        
        assert 'score' in result
        assert 0 <= result['score'] <= 1
        assert 'candidate_experience' in result
        assert 'required_experience' in result
        assert result['candidate_experience'] == 3.0
        assert result['required_experience'] == 2.0
    
    def test_score_education(self, scorer, sample_resume, sample_job_requirements):
        result = scorer._score_education(sample_resume.education, sample_job_requirements.education_requirements)
        
        assert 'score' in result
        assert 0 <= result['score'] <= 1
        assert 'status' in result
    
    def test_score_projects(self, scorer, sample_resume, sample_job_requirements):
        result = scorer._score_projects(sample_resume.projects, sample_job_requirements)
        
        assert 'score' in result
        assert 0 <= result['score'] <= 1
        assert 'total_projects' in result
        assert result['total_projects'] == len(sample_resume.projects)
    
    def test_score_certifications(self, scorer, sample_resume, sample_job_requirements):
        result = scorer._score_certifications(sample_resume.certifications, sample_job_requirements.certifications)
        
        assert 'score' in result
        assert 0 <= result['score'] <= 1.5  # Can exceed 1.0 with bonus
    
    def test_determine_verdict(self, scorer):
        assert scorer._determine_verdict(85.0) == VerdictEnum.HIGH
        assert scorer._determine_verdict(65.0) == VerdictEnum.MEDIUM
        assert scorer._determine_verdict(40.0) == VerdictEnum.LOW
    
    def test_identify_skill_gaps(self, scorer, sample_resume, sample_job_requirements):
        gaps = scorer._identify_skill_gaps(sample_resume, sample_job_requirements)
        
        assert isinstance(gaps, list)
        # Should include Docker from missing required skills
        assert 'Docker' in gaps
    
    def test_batch_score_resumes(self, scorer, sample_job_requirements):
        resumes = [
            ParsedResume(candidate_name="Alice", skills=["Python", "SQL"], education=[], experience=[], projects=[], certifications=[]),
            ParsedResume(candidate_name="Bob", skills=["Java", "Spring"], education=[], experience=[], projects=[], certifications=[])
        ]
        
        results = scorer.batch_score_resumes(resumes, sample_job_requirements)
        
        assert len(results) == 2
        assert all(isinstance(result, ScoreBreakdown) for result in results)
    
    def test_get_scoring_explanation(self, scorer, sample_resume, sample_job_requirements):
        score_breakdown = scorer.score_resume(sample_resume, sample_job_requirements)
        explanation = scorer.get_scoring_explanation(score_breakdown)
        
        assert 'overall_score' in explanation
        assert 'verdict' in explanation
        assert 'component_scores' in explanation
        assert 'strengths' in explanation
        assert 'weaknesses' in explanation
        
        # Check component scores structure
        components = explanation['component_scores']
        for component in ['skills', 'experience', 'education', 'projects', 'certifications']:
            assert component in components
            assert 'score' in components[component]
            assert 'weight' in components[component]
            assert 'contribution' in components[component]
    
    def test_identify_strengths(self, scorer):
        # Test with high scores
        high_score_breakdown = ScoreBreakdown(
            skills_score=85.0,
            experience_score=90.0,
            education_score=95.0,
            projects_score=80.0,
            certifications_score=85.0,
            overall_score=87.0,
            verdict=VerdictEnum.HIGH,
            matched_skills=[],
            missing_skills=[],
            skill_gaps=[],
            experience_analysis={'score': 0.9},
            education_analysis={'score': 0.95},
            project_analysis={'score': 0.8}
        )
        
        strengths = scorer._identify_strengths(high_score_breakdown)
        assert len(strengths) > 0
        assert any('technical skill' in strength.lower() for strength in strengths)
    
    def test_identify_weaknesses(self, scorer):
        # Test with low scores
        low_score_breakdown = ScoreBreakdown(
            skills_score=30.0,
            experience_score=25.0,
            education_score=40.0,
            projects_score=20.0,
            certifications_score=10.0,
            overall_score=26.0,
            verdict=VerdictEnum.LOW,
            matched_skills=[],
            missing_skills=['Docker', 'Kubernetes', 'React', 'Node.js', 'MongoDB'],
            skill_gaps=[],
            experience_analysis={'score': 0.25},
            education_analysis={'score': 0.4},
            project_analysis={'score': 0.2}
        )
        
        weaknesses = scorer._identify_weaknesses(low_score_breakdown)
        assert len(weaknesses) > 0
        assert any('skill gap' in weakness.lower() for weakness in weaknesses)
    
    def test_score_with_no_requirements(self, scorer):
        # Test scoring with minimal requirements
        empty_requirements = ParsedRequirements(
            required_skills=[],
            preferred_skills=[],
            min_experience_years=None,
            education_requirements=[],
            certifications=[],
            domain_experience=[]
        )
        
        minimal_resume = ParsedResume(
            candidate_name="Test User",
            skills=["Python"],
            education=[],
            experience=[],
            projects=[],
            certifications=[]
        )
        
        result = scorer.score_resume(minimal_resume, empty_requirements)
        assert isinstance(result, ScoreBreakdown)
        assert result.overall_score >= 0
    
    def test_score_with_missing_data(self, scorer, sample_job_requirements):
        # Test with resume missing various fields
        incomplete_resume = ParsedResume(
            candidate_name="Incomplete User",
            skills=[],
            education=[],
            experience=[],
            projects=[],
            certifications=[]
        )
        
        result = scorer.score_resume(incomplete_resume, sample_job_requirements)
        assert isinstance(result, ScoreBreakdown)
        assert result.overall_score >= 0  # Should handle gracefully
        assert result.verdict == VerdictEnum.LOW  # Should be low due to missing data
    
    def test_weighted_scoring(self, scorer, sample_resume, sample_job_requirements):
        result = scorer.score_resume(sample_resume, sample_job_requirements)
        
        # Check that the overall score is properly weighted
        expected_score = (
            result.skills_score * scorer.weights['skills'] +
            result.experience_score * scorer.weights['experience'] +
            result.education_score * scorer.weights['education'] +
            result.projects_score * scorer.weights['projects'] +
            result.certifications_score * scorer.weights['certifications']
        )
        
        assert abs(result.overall_score - expected_score) < 0.1  # Allow small floating point differences