from typing import Dict, List, Any, Optional, Tuple
import logging
from dataclasses import dataclass

from app.models.schemas import ParsedResume, ParsedRequirements, VerdictEnum, SkillMatch
from app.utils.feature_extraction import FeatureExtractor
from app.core.config import settings

logger = logging.getLogger(__name__)

@dataclass
class ScoreBreakdown:
    """Detailed breakdown of scoring components."""
    skills_score: float
    experience_score: float
    education_score: float
    projects_score: float
    certifications_score: float
    overall_score: float
    verdict: VerdictEnum
    
    # Detailed analysis
    matched_skills: List[SkillMatch]
    missing_skills: List[str]
    skill_gaps: List[str]
    experience_analysis: Dict[str, Any]
    education_analysis: Dict[str, Any]
    project_analysis: Dict[str, Any]

class ResumeScorer:
    def __init__(self, feature_extractor: Optional[FeatureExtractor] = None):
        self.feature_extractor = feature_extractor or FeatureExtractor()
        
        # Scoring weights from configuration
        self.weights = {
            'skills': settings.SKILLS_WEIGHT,
            'experience': settings.EXPERIENCE_WEIGHT,
            'education': settings.EDUCATION_WEIGHT,
            'projects': settings.PROJECTS_WEIGHT,
            'certifications': settings.CERTIFICATIONS_WEIGHT
        }
        
        # Score thresholds
        self.high_threshold = settings.HIGH_SCORE_THRESHOLD
        self.medium_threshold = settings.MEDIUM_SCORE_THRESHOLD

    def score_resume(self, resume: ParsedResume, job_requirements: ParsedRequirements) -> ScoreBreakdown:
        """Main method to score a resume against job requirements."""
        
        # Calculate individual component scores
        skills_analysis = self._score_skills(resume.skills, job_requirements)
        experience_analysis = self._score_experience(resume, job_requirements)
        education_analysis = self._score_education(resume.education, job_requirements.education_requirements)
        projects_analysis = self._score_projects(resume.projects, job_requirements)
        certifications_analysis = self._score_certifications(resume.certifications, job_requirements.certifications)
        
        # Extract individual scores
        skills_score = skills_analysis['score']
        experience_score = experience_analysis['score']
        education_score = education_analysis['score']
        projects_score = projects_analysis['score']
        certifications_score = certifications_analysis['score']
        
        # Calculate weighted overall score
        overall_score = (
            skills_score * self.weights['skills'] +
            experience_score * self.weights['experience'] +
            education_score * self.weights['education'] +
            projects_score * self.weights['projects'] +
            certifications_score * self.weights['certifications']
        ) * 100  # Convert to 0-100 scale
        
        # Determine verdict
        verdict = self._determine_verdict(overall_score)
        
        # Create matched skills list
        matched_skills = []
        for match in skills_analysis.get('exact_matches', []):
            matched_skills.append(SkillMatch(skill=match, score=1.0, match_type='exact'))
        
        for match in skills_analysis.get('semantic_matches', []):
            matched_skills.append(SkillMatch(
                skill=match['skill1'],
                score=match['similarity'],
                match_type='semantic'
            ))
        
        return ScoreBreakdown(
            skills_score=skills_score * 100,
            experience_score=experience_score * 100,
            education_score=education_score * 100,
            projects_score=projects_score * 100,
            certifications_score=certifications_score * 100,
            overall_score=overall_score,
            verdict=verdict,
            matched_skills=matched_skills,
            missing_skills=skills_analysis.get('missing_skills', []),
            skill_gaps=self._identify_skill_gaps(resume, job_requirements),
            experience_analysis=experience_analysis,
            education_analysis=education_analysis,
            project_analysis=projects_analysis
        )

    def _score_skills(self, candidate_skills: List[str], job_requirements: ParsedRequirements) -> Dict[str, Any]:
        """Score skills match between candidate and requirements."""
        required_skills = job_requirements.required_skills + job_requirements.preferred_skills
        
        if not required_skills:
            return {'score': 1.0, 'exact_matches': [], 'semantic_matches': [], 'missing_skills': []}
        
        # Use feature extractor to compute skill similarity
        skill_match_result = self.feature_extractor.compute_skill_similarity(
            candidate_skills, required_skills
        )
        
        # Calculate weighted score (required skills weighted more heavily)
        required_matches = self.feature_extractor.compute_skill_similarity(
            candidate_skills, job_requirements.required_skills
        )
        preferred_matches = self.feature_extractor.compute_skill_similarity(
            candidate_skills, job_requirements.preferred_skills
        )
        
        # Weight: 70% for required skills, 30% for preferred skills
        required_weight = 0.7
        preferred_weight = 0.3
        
        if job_requirements.required_skills and job_requirements.preferred_skills:
            weighted_score = (
                required_matches['combined_score'] * required_weight +
                preferred_matches['combined_score'] * preferred_weight
            )
        elif job_requirements.required_skills:
            weighted_score = required_matches['combined_score']
        elif job_requirements.preferred_skills:
            weighted_score = preferred_matches['combined_score']
        else:
            weighted_score = 1.0
        
        # Combine results
        result = skill_match_result.copy()
        result['score'] = weighted_score
        result['required_matches'] = required_matches
        result['preferred_matches'] = preferred_matches
        
        return result

    def _score_experience(self, resume: ParsedResume, job_requirements: ParsedRequirements) -> Dict[str, Any]:
        """Score experience match."""
        candidate_experience = resume.total_experience_years
        required_experience = job_requirements.min_experience_years
        
        # Base experience score
        exp_match = self.feature_extractor.compute_experience_match(
            candidate_experience, required_experience
        )
        
        # Bonus for relevant domain experience
        domain_bonus = 0.0
        if job_requirements.domain_experience and resume.experience:
            for exp in resume.experience:
                if exp.description:
                    for domain in job_requirements.domain_experience:
                        if domain.lower() in exp.description.lower():
                            domain_bonus += 0.1
                            break
        
        # Cap domain bonus at 0.3
        domain_bonus = min(domain_bonus, 0.3)
        
        final_score = min(exp_match['score'] + domain_bonus, 1.0)
        
        return {
            'score': final_score,
            'base_experience_score': exp_match['score'],
            'domain_bonus': domain_bonus,
            'candidate_experience': candidate_experience,
            'required_experience': required_experience,
            'experience_status': exp_match.get('status', 'unknown'),
            'experience_gap': exp_match.get('gap', 0),
            'experience_excess': exp_match.get('excess', 0)
        }

    def _score_education(self, candidate_education: List[Any], required_education: List[str]) -> Dict[str, Any]:
        """Score education match."""
        # Convert education objects to strings
        candidate_ed_strings = []
        for edu in candidate_education:
            if hasattr(edu, 'degree') and edu.degree:
                candidate_ed_strings.append(edu.degree)
        
        edu_match = self.feature_extractor.compute_education_match(
            candidate_ed_strings, required_education
        )
        
        return {
            'score': edu_match['score'],
            'status': edu_match['status'],
            'candidate_education': candidate_ed_strings,
            'required_education': required_education,
            'education_gap': edu_match.get('gap', 0)
        }

    def _score_projects(self, projects: List[Any], job_requirements: ParsedRequirements) -> Dict[str, Any]:
        """Score projects relevance."""
        if not projects:
            return {'score': 0.0, 'relevant_projects': 0, 'skill_overlap': 0.0}
        
        # Convert projects to dictionaries
        project_dicts = []
        for project in projects:
            project_dict = {
                'title': getattr(project, 'title', ''),
                'description': getattr(project, 'description', ''),
                'technologies': getattr(project, 'technologies', [])
            }
            project_dicts.append(project_dict)
        
        # Base project features
        project_features = self.feature_extractor.extract_project_features(project_dicts)
        
        # Calculate skill overlap with job requirements
        all_project_skills = []
        for project in project_dicts:
            all_project_skills.extend(project['technologies'])
        
        required_skills = job_requirements.required_skills + job_requirements.preferred_skills
        skill_overlap = 0.0
        
        if required_skills and all_project_skills:
            overlap_result = self.feature_extractor.compute_skill_similarity(
                all_project_skills, required_skills
            )
            skill_overlap = overlap_result['combined_score']
        
        # Combine project quality score with skill relevance
        final_score = project_features['score'] * 0.6 + skill_overlap * 0.4
        
        return {
            'score': final_score,
            'base_project_score': project_features['score'],
            'skill_overlap': skill_overlap,
            'total_projects': len(projects),
            'relevant_projects': project_features.get('unique_technologies', 0),
            'complexity_score': project_features.get('complexity_score', 0.0)
        }

    def _score_certifications(self, candidate_certs: List[str], required_certs: List[str]) -> Dict[str, Any]:
        """Score certifications match."""
        if not required_certs:
            # If no certifications required, having them is a bonus
            bonus_score = min(len(candidate_certs) * 0.1, 0.5) if candidate_certs else 0.0
            return {'score': 1.0 + bonus_score, 'bonus': bonus_score}
        
        if not candidate_certs:
            return {'score': 0.0, 'missing_certifications': required_certs}
        
        # Normalize certification names for comparison
        candidate_certs_lower = [cert.lower() for cert in candidate_certs]
        required_certs_lower = [cert.lower() for cert in required_certs]
        
        matches = 0
        for req_cert in required_certs_lower:
            for cand_cert in candidate_certs_lower:
                if req_cert in cand_cert or cand_cert in req_cert:
                    matches += 1
                    break
        
        score = matches / len(required_certs) if required_certs else 1.0
        
        # Bonus for additional certifications
        additional_certs = len(candidate_certs) - matches
        bonus = min(additional_certs * 0.05, 0.2)
        
        return {
            'score': min(score + bonus, 1.0),
            'base_score': score,
            'bonus': bonus,
            'matched_certifications': matches,
            'total_required': len(required_certs),
            'additional_certifications': additional_certs
        }

    def _determine_verdict(self, overall_score: float) -> VerdictEnum:
        """Determine the final verdict based on overall score."""
        if overall_score >= self.high_threshold:
            return VerdictEnum.HIGH
        elif overall_score >= self.medium_threshold:
            return VerdictEnum.MEDIUM
        else:
            return VerdictEnum.LOW

    def _identify_skill_gaps(self, resume: ParsedResume, job_requirements: ParsedRequirements) -> List[str]:
        """Identify critical skill gaps."""
        gaps = []
        
        # Required skills that are completely missing
        skill_match = self.feature_extractor.compute_skill_similarity(
            resume.skills, job_requirements.required_skills
        )
        
        missing_required = skill_match.get('missing_skills', [])
        
        # Prioritize gaps by importance (based on frequency in job requirements)
        for skill in missing_required:
            gaps.append(skill)
        
        # Add preferred skills that could significantly boost the score
        preferred_match = self.feature_extractor.compute_skill_similarity(
            resume.skills, job_requirements.preferred_skills
        )
        
        missing_preferred = preferred_match.get('missing_skills', [])
        
        # Add top missing preferred skills
        for skill in missing_preferred[:3]:  # Top 3 missing preferred skills
            if skill not in gaps:
                gaps.append(skill)
        
        return gaps

    def batch_score_resumes(self, resumes: List[ParsedResume], job_requirements: ParsedRequirements) -> List[ScoreBreakdown]:
        """Score multiple resumes efficiently."""
        results = []
        
        for resume in resumes:
            try:
                score_breakdown = self.score_resume(resume, job_requirements)
                results.append(score_breakdown)
            except Exception as e:
                logger.error(f"Error scoring resume: {str(e)}")
                # Create a default low score for failed resumes
                results.append(ScoreBreakdown(
                    skills_score=0.0,
                    experience_score=0.0,
                    education_score=0.0,
                    projects_score=0.0,
                    certifications_score=0.0,
                    overall_score=0.0,
                    verdict=VerdictEnum.LOW,
                    matched_skills=[],
                    missing_skills=[],
                    skill_gaps=[],
                    experience_analysis={'score': 0.0, 'status': 'error'},
                    education_analysis={'score': 0.0, 'status': 'error'},
                    project_analysis={'score': 0.0}
                ))
        
        return results

    def get_scoring_explanation(self, score_breakdown: ScoreBreakdown) -> Dict[str, Any]:
        """Generate detailed explanation of the scoring."""
        explanation = {
            'overall_score': score_breakdown.overall_score,
            'verdict': score_breakdown.verdict.value,
            'component_scores': {
                'skills': {
                    'score': score_breakdown.skills_score,
                    'weight': self.weights['skills'] * 100,
                    'contribution': score_breakdown.skills_score * self.weights['skills']
                },
                'experience': {
                    'score': score_breakdown.experience_score,
                    'weight': self.weights['experience'] * 100,
                    'contribution': score_breakdown.experience_score * self.weights['experience']
                },
                'education': {
                    'score': score_breakdown.education_score,
                    'weight': self.weights['education'] * 100,
                    'contribution': score_breakdown.education_score * self.weights['education']
                },
                'projects': {
                    'score': score_breakdown.projects_score,
                    'weight': self.weights['projects'] * 100,
                    'contribution': score_breakdown.projects_score * self.weights['projects']
                },
                'certifications': {
                    'score': score_breakdown.certifications_score,
                    'weight': self.weights['certifications'] * 100,
                    'contribution': score_breakdown.certifications_score * self.weights['certifications']
                }
            },
            'strengths': self._identify_strengths(score_breakdown),
            'weaknesses': self._identify_weaknesses(score_breakdown),
            'matched_skills_count': len(score_breakdown.matched_skills),
            'missing_skills_count': len(score_breakdown.missing_skills),
            'critical_gaps': score_breakdown.skill_gaps[:5]  # Top 5 critical gaps
        }
        
        return explanation

    def _identify_strengths(self, score_breakdown: ScoreBreakdown) -> List[str]:
        """Identify candidate strengths based on scores."""
        strengths = []
        
        if score_breakdown.skills_score >= 75:
            strengths.append("Strong technical skill alignment")
        
        if score_breakdown.experience_score >= 80:
            strengths.append("Excellent experience match")
        
        if score_breakdown.education_score >= 90:
            strengths.append("Education requirements fully met")
        
        if score_breakdown.projects_score >= 70:
            strengths.append("Relevant project experience")
        
        if score_breakdown.certifications_score >= 80:
            strengths.append("Strong certification portfolio")
        
        if len(score_breakdown.matched_skills) >= 10:
            strengths.append("Broad technical skill coverage")
        
        return strengths

    def _identify_weaknesses(self, score_breakdown: ScoreBreakdown) -> List[str]:
        """Identify candidate weaknesses based on scores."""
        weaknesses = []
        
        if score_breakdown.skills_score < 50:
            weaknesses.append("Significant skill gaps")
        
        if score_breakdown.experience_score < 40:
            weaknesses.append("Insufficient relevant experience")
        
        if score_breakdown.education_score < 60:
            weaknesses.append("Education requirements not fully met")
        
        if score_breakdown.projects_score < 30:
            weaknesses.append("Limited relevant project experience")
        
        if len(score_breakdown.missing_skills) >= 5:
            weaknesses.append("Multiple critical skills missing")
        
        return weaknesses