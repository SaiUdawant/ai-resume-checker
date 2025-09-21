from typing import List, Dict, Any, Optional
import logging
from datetime import datetime
import random

from app.models.schemas import ParsedResume, ParsedRequirements
from app.scoring.resume_scorer import ScoreBreakdown
from app.core.config import settings

logger = logging.getLogger(__name__)

class FeedbackGenerator:
    def __init__(self):
        # Templates for different types of feedback
        self.skill_feedback_templates = {
            'missing_critical': [
                "Your resume would benefit significantly from highlighting experience with {skill}.",
                "Consider gaining experience in {skill} as it's essential for this role.",
                "Adding {skill} to your skillset would make you a stronger candidate.",
                "Experience with {skill} is crucial for this position and appears to be missing from your background."
            ],
            'missing_preferred': [
                "While not required, experience with {skill} would strengthen your application.",
                "Consider learning {skill} to enhance your profile for similar roles.",
                "Adding {skill} to your skillset would give you a competitive edge.",
                "Experience with {skill} would be a valuable addition to your profile."
            ],
            'skill_strength': [
                "Your expertise in {skill} is well-aligned with the job requirements.",
                "Your {skill} experience is a strong match for this position.",
                "Your background in {skill} is exactly what this role requires."
            ]
        }
        
        self.experience_feedback_templates = {
            'insufficient': [
                "This role requires {required} years of experience, while you have {actual} years. Consider highlighting transferable skills or relevant projects.",
                "To bridge the {gap}-year experience gap, emphasize your rapid learning ability and relevant achievements.",
                "While you have {actual} years of experience versus the required {required}, focus on the depth and impact of your contributions."
            ],
            'exceeds': [
                "Your {actual} years of experience exceeds the {required} years required, positioning you as a senior candidate.",
                "With {actual} years of experience, you bring valuable expertise that goes beyond the minimum {required} years required."
            ],
            'good_match': [
                "Your {actual} years of experience aligns well with the {required} years required for this role.",
                "Your experience level is a good fit for this position's requirements."
            ]
        }
        
        self.project_feedback_templates = {
            'lacking': [
                "Adding relevant projects that showcase {skills} would strengthen your application.",
                "Consider including projects that demonstrate your experience with {skills}.",
                "Your resume would benefit from highlighting projects involving {skills}."
            ],
            'good': [
                "Your project portfolio demonstrates practical application of relevant technologies.",
                "Your projects show hands-on experience with the required skill set."
            ]
        }
        
        self.education_feedback_templates = {
            'missing': [
                "This role typically requires a {degree} degree. Consider highlighting relevant coursework or certifications.",
                "While a {degree} degree is preferred, strong practical experience can compensate.",
                "Consider pursuing relevant certifications to strengthen your educational background."
            ],
            'sufficient': [
                "Your educational background meets the requirements for this position.",
                "Your degree aligns well with the educational requirements."
            ]
        }
        
        self.improvement_suggestions = {
            'skills': [
                "Take online courses in {skill} through platforms like Coursera, Udemy, or edX",
                "Build a project using {skill} and showcase it on GitHub",
                "Contribute to open-source projects that use {skill}",
                "Earn industry certifications related to {skill}",
                "Join communities and forums focused on {skill}"
            ],
            'experience': [
                "Volunteer for projects that require the needed experience",
                "Take on side projects or freelance work to build relevant experience",
                "Seek mentorship from professionals in your target field",
                "Consider internships or entry-level positions to gain experience",
                "Participate in hackathons or coding challenges"
            ],
            'projects': [
                "Develop a comprehensive portfolio project showcasing multiple skills",
                "Contribute to open-source projects in your area of interest",
                "Create projects that solve real-world problems",
                "Document your projects thoroughly with clear explanations",
                "Deploy your projects and make them publicly accessible"
            ]
        }

    def generate_comprehensive_feedback(
        self, 
        resume: ParsedResume, 
        job_requirements: ParsedRequirements, 
        score_breakdown: ScoreBreakdown
    ) -> Dict[str, Any]:
        """Generate comprehensive feedback for the candidate."""
        
        feedback = {
            'overall_assessment': self._generate_overall_assessment(score_breakdown),
            'strengths': self._identify_strengths(score_breakdown),
            'areas_for_improvement': self._identify_improvements(score_breakdown),
            'skill_analysis': self._generate_skill_feedback(resume, job_requirements, score_breakdown),
            'experience_feedback': self._generate_experience_feedback(resume, job_requirements, score_breakdown),
            'project_feedback': self._generate_project_feedback(resume, job_requirements, score_breakdown),
            'education_feedback': self._generate_education_feedback(resume, job_requirements, score_breakdown),
            'actionable_suggestions': self._generate_suggestions(score_breakdown),
            'recommended_skills_to_learn': self._recommend_skills_to_learn(score_breakdown),
            'next_steps': self._generate_next_steps(score_breakdown),
            'estimated_improvement_timeline': self._estimate_improvement_timeline(score_breakdown)
        }
        
        return feedback

    def _generate_overall_assessment(self, score_breakdown: ScoreBreakdown) -> str:
        """Generate overall assessment based on score."""
        score = score_breakdown.overall_score
        verdict = score_breakdown.verdict.value
        
        if score >= 85:
            return f"Excellent match! Your profile strongly aligns with the job requirements with a {score:.1f}% match score. You appear to be an ideal candidate for this position."
        elif score >= 75:
            return f"Strong candidate with a {score:.1f}% match score. Your profile shows good alignment with most requirements, with some minor areas for enhancement."
        elif score >= 60:
            return f"Good potential with a {score:.1f}% match score. You have a solid foundation that matches several key requirements, but some important skills or experience gaps need attention."
        elif score >= 40:
            return f"Moderate fit with a {score:.1f}% match score. While you have some relevant experience, significant skill gaps need to be addressed to be competitive for this role."
        else:
            return f"Current match score is {score:.1f}%. Substantial skill development and experience building would be needed to be competitive for this position."

    def _identify_strengths(self, score_breakdown: ScoreBreakdown) -> List[str]:
        """Identify candidate's key strengths."""
        strengths = []
        
        # Skills strengths
        if score_breakdown.skills_score >= 70:
            matched_count = len(score_breakdown.matched_skills)
            strengths.append(f"Strong technical alignment with {matched_count} matching skills")
            
            # Highlight top skills
            top_skills = [skill.skill for skill in score_breakdown.matched_skills[:5]]
            if top_skills:
                strengths.append(f"Particularly strong in: {', '.join(top_skills)}")
        
        # Experience strengths
        if score_breakdown.experience_score >= 75:
            exp_analysis = score_breakdown.experience_analysis
            if exp_analysis.get('experience_status') == 'exceeds':
                strengths.append(f"Extensive experience ({exp_analysis.get('candidate_experience', 0)} years) exceeds requirements")
            else:
                strengths.append("Experience level aligns well with requirements")
        
        # Education strengths
        if score_breakdown.education_score >= 80:
            strengths.append("Educational background meets or exceeds requirements")
        
        # Project strengths
        if score_breakdown.projects_score >= 60:
            project_analysis = score_breakdown.project_analysis
            strengths.append(f"Solid project portfolio with {project_analysis.get('total_projects', 0)} relevant projects")
        
        # Certification strengths
        if score_breakdown.certifications_score >= 70:
            strengths.append("Strong certification portfolio demonstrates continuous learning")
        
        return strengths

    def _identify_improvements(self, score_breakdown: ScoreBreakdown) -> List[str]:
        """Identify areas needing improvement."""
        improvements = []
        
        # Skills improvements
        if score_breakdown.skills_score < 60:
            missing_count = len(score_breakdown.missing_skills)
            improvements.append(f"Technical skills gap: {missing_count} required skills are missing")
        
        # Experience improvements
        if score_breakdown.experience_score < 50:
            exp_analysis = score_breakdown.experience_analysis
            if exp_analysis.get('experience_gap', 0) > 0:
                improvements.append(f"Experience gap: {exp_analysis['experience_gap']} years below requirement")
        
        # Project improvements
        if score_breakdown.projects_score < 40:
            improvements.append("Limited relevant project experience showcased")
        
        # Education improvements
        if score_breakdown.education_score < 70:
            improvements.append("Educational qualifications could be strengthened")
        
        return improvements

    def _generate_skill_feedback(
        self, 
        resume: ParsedResume, 
        job_requirements: ParsedRequirements, 
        score_breakdown: ScoreBreakdown
    ) -> Dict[str, Any]:
        """Generate detailed skill-specific feedback."""
        
        skill_feedback = {
            'matched_skills': [],
            'missing_critical_skills': [],
            'missing_preferred_skills': [],
            'skill_recommendations': []
        }
        
        # Matched skills feedback
        for skill_match in score_breakdown.matched_skills[:10]:  # Top 10 matches
            template = random.choice(self.skill_feedback_templates['skill_strength'])
            feedback_text = template.format(skill=skill_match.skill)
            skill_feedback['matched_skills'].append({
                'skill': skill_match.skill,
                'feedback': feedback_text,
                'match_type': skill_match.match_type,
                'score': skill_match.score
            })
        
        # Missing critical skills
        missing_required = [skill for skill in score_breakdown.missing_skills 
                          if skill in job_requirements.required_skills]
        
        for skill in missing_required[:5]:  # Top 5 missing required
            template = random.choice(self.skill_feedback_templates['missing_critical'])
            feedback_text = template.format(skill=skill)
            skill_feedback['missing_critical_skills'].append({
                'skill': skill,
                'feedback': feedback_text,
                'priority': 'high'
            })
        
        # Missing preferred skills
        missing_preferred = [skill for skill in score_breakdown.missing_skills 
                           if skill in job_requirements.preferred_skills]
        
        for skill in missing_preferred[:3]:  # Top 3 missing preferred
            template = random.choice(self.skill_feedback_templates['missing_preferred'])
            feedback_text = template.format(skill=skill)
            skill_feedback['missing_preferred_skills'].append({
                'skill': skill,
                'feedback': feedback_text,
                'priority': 'medium'
            })
        
        return skill_feedback

    def _generate_experience_feedback(
        self, 
        resume: ParsedResume, 
        job_requirements: ParsedRequirements, 
        score_breakdown: ScoreBreakdown
    ) -> Dict[str, str]:
        """Generate experience-specific feedback."""
        
        exp_analysis = score_breakdown.experience_analysis
        candidate_exp = exp_analysis.get('candidate_experience', 0)
        required_exp = exp_analysis.get('required_experience', 0)
        status = exp_analysis.get('experience_status', 'unknown')
        
        if status == 'exceeds':
            template = random.choice(self.experience_feedback_templates['exceeds'])
            feedback = template.format(actual=candidate_exp, required=required_exp)
        elif status == 'below':
            gap = exp_analysis.get('experience_gap', 0)
            template = random.choice(self.experience_feedback_templates['insufficient'])
            feedback = template.format(
                required=required_exp, 
                actual=candidate_exp, 
                gap=gap
            )
        else:
            template = random.choice(self.experience_feedback_templates['good_match'])
            feedback = template.format(actual=candidate_exp, required=required_exp)
        
        return {
            'overall_feedback': feedback,
            'experience_status': status,
            'years_gap': exp_analysis.get('experience_gap', 0) if status == 'below' else 0
        }

    def _generate_project_feedback(
        self, 
        resume: ParsedResume, 
        job_requirements: ParsedRequirements, 
        score_breakdown: ScoreBreakdown
    ) -> Dict[str, Any]:
        """Generate project-specific feedback."""
        
        project_analysis = score_breakdown.project_analysis
        project_count = project_analysis.get('total_projects', 0)
        skill_overlap = project_analysis.get('skill_overlap', 0.0)
        
        if project_count == 0:
            missing_skills = score_breakdown.missing_skills[:3]
            template = random.choice(self.project_feedback_templates['lacking'])
            feedback = template.format(skills=', '.join(missing_skills))
            
            return {
                'feedback': feedback,
                'project_count': 0,
                'recommendations': [
                    f"Create a project using {skill}" for skill in missing_skills
                ]
            }
        elif skill_overlap >= 0.6:
            template = random.choice(self.project_feedback_templates['good'])
            feedback = template
        else:
            missing_skills = score_breakdown.missing_skills[:3]
            template = random.choice(self.project_feedback_templates['lacking'])
            feedback = template.format(skills=', '.join(missing_skills))
        
        return {
            'feedback': feedback,
            'project_count': project_count,
            'skill_overlap_score': skill_overlap * 100,
            'recommendations': self._generate_project_recommendations(score_breakdown)
        }

    def _generate_education_feedback(
        self, 
        resume: ParsedResume, 
        job_requirements: ParsedRequirements, 
        score_breakdown: ScoreBreakdown
    ) -> Dict[str, Any]:
        """Generate education-specific feedback."""
        
        ed_analysis = score_breakdown.education_analysis
        required_education = job_requirements.education_requirements
        
        if not required_education:
            return {
                'feedback': "No specific educational requirements for this role.",
                'status': 'not_applicable'
            }
        
        if ed_analysis.get('status') == 'meets_requirements':
            template = random.choice(self.education_feedback_templates['sufficient'])
            feedback = template
            status = 'sufficient'
        else:
            # Find the most relevant degree requirement
            primary_degree = required_education[0] if required_education else "Bachelor's"
            template = random.choice(self.education_feedback_templates['missing'])
            feedback = template.format(degree=primary_degree)
            status = 'insufficient'
        
        return {
            'feedback': feedback,
            'status': status,
            'required_education': required_education,
            'candidate_education': ed_analysis.get('candidate_education', [])
        }

    def _generate_suggestions(self, score_breakdown: ScoreBreakdown) -> List[Dict[str, Any]]:
        """Generate actionable improvement suggestions."""
        suggestions = []
        
        # Skill-based suggestions
        for skill in score_breakdown.skill_gaps[:5]:
            skill_suggestions = random.sample(self.improvement_suggestions['skills'], 2)
            for suggestion_template in skill_suggestions:
                suggestions.append({
                    'category': 'skills',
                    'priority': 'high',
                    'action': suggestion_template.format(skill=skill),
                    'skill': skill,
                    'estimated_time': '2-6 months'
                })
        
        # Experience-based suggestions
        if score_breakdown.experience_score < 60:
            exp_suggestions = random.sample(self.improvement_suggestions['experience'], 2)
            for suggestion in exp_suggestions:
                suggestions.append({
                    'category': 'experience',
                    'priority': 'medium',
                    'action': suggestion,
                    'estimated_time': '6-12 months'
                })
        
        # Project-based suggestions
        if score_breakdown.projects_score < 50:
            project_suggestions = random.sample(self.improvement_suggestions['projects'], 2)
            for suggestion in project_suggestions:
                suggestions.append({
                    'category': 'projects',
                    'priority': 'medium',
                    'action': suggestion,
                    'estimated_time': '1-3 months'
                })
        
        return suggestions

    def _generate_project_recommendations(self, score_breakdown: ScoreBreakdown) -> List[str]:
        """Generate specific project recommendations."""
        recommendations = []
        missing_skills = score_breakdown.skill_gaps[:3]
        
        project_ideas = {
            'python': "Build a web scraping tool or data analysis dashboard",
            'javascript': "Create a full-stack web application with modern frameworks",
            'react': "Develop a responsive single-page application",
            'machine learning': "Build a predictive model with real-world data",
            'sql': "Design and implement a database-driven application",
            'docker': "Containerize an existing application",
            'aws': "Deploy a cloud-based application with CI/CD pipeline"
        }
        
        for skill in missing_skills:
            skill_lower = skill.lower()
            for key, idea in project_ideas.items():
                if key in skill_lower:
                    recommendations.append(f"{idea} to demonstrate {skill} expertise")
                    break
            else:
                recommendations.append(f"Create a project showcasing {skill} capabilities")
        
        return recommendations

    def _recommend_skills_to_learn(self, score_breakdown: ScoreBreakdown) -> List[Dict[str, Any]]:
        """Recommend skills to learn based on gaps."""
        recommendations = []
        
        # Prioritize missing skills
        skill_gaps = score_breakdown.skill_gaps[:8]  # Top 8 gaps
        
        # Categorize skills by learning difficulty/time
        quick_skills = ['git', 'linux', 'bash', 'sql', 'html', 'css']
        medium_skills = ['javascript', 'python', 'java', 'react', 'docker']
        advanced_skills = ['machine learning', 'kubernetes', 'aws', 'microservices']
        
        for skill in skill_gaps:
            skill_lower = skill.lower()
            
            if any(quick in skill_lower for quick in quick_skills):
                difficulty = 'beginner'
                time_estimate = '2-4 weeks'
                priority = 'high'
            elif any(medium in skill_lower for medium in medium_skills):
                difficulty = 'intermediate'
                time_estimate = '2-4 months'
                priority = 'high'
            elif any(advanced in skill_lower for advanced in advanced_skills):
                difficulty = 'advanced'
                time_estimate = '4-8 months'
                priority = 'medium'
            else:
                difficulty = 'intermediate'
                time_estimate = '1-3 months'
                priority = 'medium'
            
            recommendations.append({
                'skill': skill,
                'difficulty': difficulty,
                'estimated_learning_time': time_estimate,
                'priority': priority,
                'learning_resources': self._get_learning_resources(skill)
            })
        
        return recommendations

    def _get_learning_resources(self, skill: str) -> List[str]:
        """Get learning resources for a specific skill."""
        resources = {
            'python': ['Python.org Tutorial', 'Codecademy Python Course', 'Real Python'],
            'javascript': ['MDN Web Docs', 'JavaScript.info', 'FreeCodeCamp'],
            'react': ['React Official Docs', 'React Tutorial', 'Scrimba React Course'],
            'machine learning': ['Coursera ML Course', 'Kaggle Learn', 'Fast.ai'],
            'aws': ['AWS Training', 'A Cloud Guru', 'AWS Free Tier'],
            'docker': ['Docker Official Docs', 'Docker Mastery Course', 'Play with Docker'],
            'sql': ['W3Schools SQL', 'SQLBolt', 'HackerRank SQL']
        }
        
        skill_lower = skill.lower()
        for key, resource_list in resources.items():
            if key in skill_lower:
                return resource_list
        
        # Default resources
        return ['Online courses', 'Official documentation', 'Practice projects']

    def _generate_next_steps(self, score_breakdown: ScoreBreakdown) -> List[str]:
        """Generate immediate next steps."""
        next_steps = []
        
        if score_breakdown.overall_score >= 75:
            next_steps = [
                "Your profile is strong - consider applying to similar roles",
                "Highlight your matching skills prominently in your resume",
                "Prepare for interviews by reviewing the matched technical skills",
                "Consider reaching out to professionals in this field for networking"
            ]
        elif score_breakdown.overall_score >= 50:
            next_steps = [
                f"Focus on learning the top 3 missing skills: {', '.join(score_breakdown.skill_gaps[:3])}",
                "Build 1-2 projects showcasing the required technologies",
                "Update your resume to better highlight relevant experience",
                "Consider taking online courses for missing technical skills"
            ]
        else:
            next_steps = [
                f"Prioritize learning core skills: {', '.join(score_breakdown.skill_gaps[:5])}",
                "Build a portfolio of projects demonstrating these skills",
                "Consider entry-level positions or internships in this field",
                "Join relevant communities and attend industry events",
                "Seek mentorship from professionals in your target domain"
            ]
        
        return next_steps

    def _estimate_improvement_timeline(self, score_breakdown: ScoreBreakdown) -> Dict[str, str]:
        """Estimate timeline to improve candidacy."""
        current_score = score_breakdown.overall_score
        
        if current_score >= 75:
            return {
                '3_months': 'Ready to apply with minor resume optimizations',
                '6_months': 'Excellent candidate with additional skill development',
                '12_months': 'Senior-level candidate with extensive experience'
            }
        elif current_score >= 50:
            return {
                '3_months': 'Moderate improvement with focused skill development',
                '6_months': 'Strong candidate with project portfolio and skills',
                '12_months': 'Highly competitive candidate with comprehensive experience'
            }
        else:
            return {
                '3_months': 'Basic skill foundation established',
                '6_months': 'Entry-level readiness with core skills',
                '12_months': 'Competitive candidate with solid experience and portfolio'
            }

    def generate_resume_optimization_suggestions(
        self, 
        resume: ParsedResume, 
        score_breakdown: ScoreBreakdown
    ) -> List[str]:
        """Generate specific resume optimization suggestions."""
        suggestions = []
        
        # Skills section optimization
        if score_breakdown.matched_skills:
            matched_skills = [skill.skill for skill in score_breakdown.matched_skills]
            suggestions.append(f"Highlight these matching skills prominently: {', '.join(matched_skills[:5])}")
        
        # Experience section optimization
        if score_breakdown.experience_score < 70:
            suggestions.append("Quantify your achievements with specific metrics and results")
            suggestions.append("Use action verbs to describe your accomplishments")
        
        # Projects section optimization
        if score_breakdown.projects_score < 60:
            suggestions.append("Add more detailed project descriptions with technologies used")
            suggestions.append("Include links to GitHub repositories or live demos")
        
        # Missing skills section
        if score_breakdown.missing_skills:
            missing_top = score_breakdown.missing_skills[:3]
            suggestions.append(f"Consider adding these relevant skills if you have them: {', '.join(missing_top)}")
        
        return suggestions