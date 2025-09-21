from typing import List, Optional, Dict, Any
import logging

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.database import Job, Resume, Evaluation
from app.models.schemas import (
    EvaluationCreate, EvaluationResponse, BatchEvaluationRequest, 
    BatchEvaluationResponse, ParsedResume, ParsedRequirements
)
from app.scoring.resume_scorer import ResumeScorer
from app.utils.feature_extraction import FeatureExtractor
from app.utils.feedback_generator import FeedbackGenerator

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize components
feature_extractor = FeatureExtractor()
resume_scorer = ResumeScorer(feature_extractor)
feedback_generator = FeedbackGenerator()

@router.post("/evaluate", response_model=EvaluationResponse)
async def evaluate_resume(
    job_id: int,
    resume_id: int,
    db: Session = Depends(get_db)
):
    """Evaluate a single resume against a job."""
    try:
        # Get job and resume
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        # Check if evaluation already exists
        existing_eval = db.query(Evaluation).filter(
            Evaluation.job_id == job_id,
            Evaluation.resume_id == resume_id
        ).first()
        
        if existing_eval:
            return existing_eval
        
        # Parse data
        parsed_resume = ParsedResume(**resume.parsed_data)
        job_requirements = ParsedRequirements(**job.requirements)
        
        # Score resume
        score_breakdown = resume_scorer.score_resume(parsed_resume, job_requirements)
        
        # Generate feedback
        feedback_data = feedback_generator.generate_comprehensive_feedback(
            parsed_resume, job_requirements, score_breakdown
        )
        
        # Create evaluation record
        evaluation = Evaluation(
            job_id=job_id,
            resume_id=resume_id,
            overall_score=score_breakdown.overall_score,
            skills_score=score_breakdown.skills_score,
            experience_score=score_breakdown.experience_score,
            education_score=score_breakdown.education_score,
            projects_score=score_breakdown.projects_score,
            certifications_score=score_breakdown.certifications_score,
            verdict=score_breakdown.verdict.value,
            matched_skills=[skill.dict() for skill in score_breakdown.matched_skills],
            missing_skills=score_breakdown.missing_skills,
            feedback=feedback_data['overall_assessment'],
            suggestions=feedback_data['actionable_suggestions']
        )
        
        db.add(evaluation)
        db.commit()
        db.refresh(evaluation)
        
        # Add resume data to response
        evaluation.resume = resume
        
        logger.info(f"Created evaluation for job {job_id}, resume {resume_id}")
        return evaluation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error evaluating resume: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch-evaluate", response_model=BatchEvaluationResponse)
async def batch_evaluate_resumes(
    request: BatchEvaluationRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Evaluate multiple resumes against a job."""
    try:
        # Get job
        job = db.query(Job).filter(Job.id == request.job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Get resumes
        resumes = db.query(Resume).filter(Resume.id.in_(request.resume_ids)).all()
        
        if not resumes:
            raise HTTPException(status_code=404, detail="No resumes found")
        
        evaluations = []
        job_requirements = ParsedRequirements(**job.requirements)
        
        for resume in resumes:
            try:
                # Check if evaluation already exists
                existing_eval = db.query(Evaluation).filter(
                    Evaluation.job_id == request.job_id,
                    Evaluation.resume_id == resume.id
                ).first()
                
                if existing_eval:
                    existing_eval.resume = resume
                    evaluations.append(existing_eval)
                    continue
                
                # Parse resume data
                parsed_resume = ParsedResume(**resume.parsed_data)
                
                # Score resume
                score_breakdown = resume_scorer.score_resume(parsed_resume, job_requirements)
                
                # Generate feedback
                feedback_data = feedback_generator.generate_comprehensive_feedback(
                    parsed_resume, job_requirements, score_breakdown
                )
                
                # Create evaluation record
                evaluation = Evaluation(
                    job_id=request.job_id,
                    resume_id=resume.id,
                    overall_score=score_breakdown.overall_score,
                    skills_score=score_breakdown.skills_score,
                    experience_score=score_breakdown.experience_score,
                    education_score=score_breakdown.education_score,
                    projects_score=score_breakdown.projects_score,
                    certifications_score=score_breakdown.certifications_score,
                    verdict=score_breakdown.verdict.value,
                    matched_skills=[skill.dict() for skill in score_breakdown.matched_skills],
                    missing_skills=score_breakdown.missing_skills,
                    feedback=feedback_data['overall_assessment'],
                    suggestions=feedback_data['actionable_suggestions']
                )
                
                db.add(evaluation)
                
                # Add resume data to response
                evaluation.resume = resume
                evaluations.append(evaluation)
                
            except Exception as e:
                logger.error(f"Error evaluating resume {resume.id}: {str(e)}")
                continue
        
        # Commit all evaluations
        db.commit()
        
        # Refresh all evaluations
        for evaluation in evaluations:
            if hasattr(evaluation, 'id'):  # Only refresh persisted objects
                db.refresh(evaluation)
        
        # Sort by overall score (descending)
        evaluations.sort(key=lambda x: x.overall_score, reverse=True)
        
        logger.info(f"Batch evaluated {len(evaluations)} resumes for job {request.job_id}")
        
        return BatchEvaluationResponse(
            job_id=request.job_id,
            total_resumes=len(evaluations),
            evaluations=evaluations
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in batch evaluation: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/job/{job_id}", response_model=List[EvaluationResponse])
async def get_evaluations_for_job(
    job_id: int,
    skip: int = 0,
    limit: int = 100,
    sort_by: str = "overall_score",
    order: str = "desc",
    db: Session = Depends(get_db)
):
    """Get all evaluations for a specific job."""
    try:
        # Validate job exists
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        # Build query
        query = db.query(Evaluation).filter(Evaluation.job_id == job_id)
        
        # Apply sorting
        if sort_by == "overall_score":
            if order == "desc":
                query = query.order_by(Evaluation.overall_score.desc())
            else:
                query = query.order_by(Evaluation.overall_score.asc())
        elif sort_by == "created_at":
            if order == "desc":
                query = query.order_by(Evaluation.created_at.desc())
            else:
                query = query.order_by(Evaluation.created_at.asc())
        
        # Apply pagination
        evaluations = query.offset(skip).limit(limit).all()
        
        return evaluations
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting evaluations for job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/resume/{resume_id}", response_model=List[EvaluationResponse])
async def get_evaluations_for_resume(
    resume_id: int,
    db: Session = Depends(get_db)
):
    """Get all evaluations for a specific resume."""
    try:
        # Validate resume exists
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise HTTPException(status_code=404, detail="Resume not found")
        
        evaluations = db.query(Evaluation).filter(
            Evaluation.resume_id == resume_id
        ).order_by(Evaluation.overall_score.desc()).all()
        
        return evaluations
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting evaluations for resume {resume_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{evaluation_id}", response_model=EvaluationResponse)
async def get_evaluation(evaluation_id: int, db: Session = Depends(get_db)):
    """Get a specific evaluation by ID."""
    try:
        evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
        if not evaluation:
            raise HTTPException(status_code=404, detail="Evaluation not found")
        return evaluation
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting evaluation {evaluation_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{evaluation_id}/detailed-feedback")
async def get_detailed_feedback(evaluation_id: int, db: Session = Depends(get_db)):
    """Get detailed feedback for an evaluation."""
    try:
        evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
        if not evaluation:
            raise HTTPException(status_code=404, detail="Evaluation not found")
        
        # Get related data
        job = db.query(Job).filter(Job.id == evaluation.job_id).first()
        resume = db.query(Resume).filter(Resume.id == evaluation.resume_id).first()
        
        if not job or not resume:
            raise HTTPException(status_code=404, detail="Related job or resume not found")
        
        # Parse data
        parsed_resume = ParsedResume(**resume.parsed_data)
        job_requirements = ParsedRequirements(**job.requirements)
        
        # Recreate score breakdown from evaluation data
        from app.scoring.resume_scorer import ScoreBreakdown
        from app.models.schemas import VerdictEnum, SkillMatch
        
        matched_skills = [SkillMatch(**skill) for skill in evaluation.matched_skills]
        
        score_breakdown = ScoreBreakdown(
            skills_score=evaluation.skills_score,
            experience_score=evaluation.experience_score,
            education_score=evaluation.education_score,
            projects_score=evaluation.projects_score,
            certifications_score=evaluation.certifications_score,
            overall_score=evaluation.overall_score,
            verdict=VerdictEnum(evaluation.verdict),
            matched_skills=matched_skills,
            missing_skills=evaluation.missing_skills,
            skill_gaps=evaluation.missing_skills[:5],  # Use missing skills as gaps
            experience_analysis={'score': evaluation.experience_score / 100},
            education_analysis={'score': evaluation.education_score / 100},
            project_analysis={'score': evaluation.projects_score / 100}
        )
        
        # Generate comprehensive feedback
        detailed_feedback = feedback_generator.generate_comprehensive_feedback(
            parsed_resume, job_requirements, score_breakdown
        )
        
        return {
            "evaluation_id": evaluation_id,
            "candidate_name": resume.candidate_name,
            "job_title": job.title,
            "overall_score": evaluation.overall_score,
            "verdict": evaluation.verdict,
            "detailed_feedback": detailed_feedback,
            "scoring_explanation": resume_scorer.get_scoring_explanation(score_breakdown)
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting detailed feedback for evaluation {evaluation_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{evaluation_id}")
async def delete_evaluation(evaluation_id: int, db: Session = Depends(get_db)):
    """Delete an evaluation."""
    try:
        evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
        if not evaluation:
            raise HTTPException(status_code=404, detail="Evaluation not found")
        
        db.delete(evaluation)
        db.commit()
        
        logger.info(f"Deleted evaluation with ID: {evaluation_id}")
        return {"message": f"Evaluation {evaluation_id} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting evaluation {evaluation_id}: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/{evaluation_id}/regenerate")
async def regenerate_evaluation(evaluation_id: int, db: Session = Depends(get_db)):
    """Regenerate an evaluation with updated scoring."""
    try:
        evaluation = db.query(Evaluation).filter(Evaluation.id == evaluation_id).first()
        if not evaluation:
            raise HTTPException(status_code=404, detail="Evaluation not found")
        
        # Get related data
        job = db.query(Job).filter(Job.id == evaluation.job_id).first()
        resume = db.query(Resume).filter(Resume.id == evaluation.resume_id).first()
        
        # Parse data
        parsed_resume = ParsedResume(**resume.parsed_data)
        job_requirements = ParsedRequirements(**job.requirements)
        
        # Rescore resume
        score_breakdown = resume_scorer.score_resume(parsed_resume, job_requirements)
        
        # Generate new feedback
        feedback_data = feedback_generator.generate_comprehensive_feedback(
            parsed_resume, job_requirements, score_breakdown
        )
        
        # Update evaluation
        evaluation.overall_score = score_breakdown.overall_score
        evaluation.skills_score = score_breakdown.skills_score
        evaluation.experience_score = score_breakdown.experience_score
        evaluation.education_score = score_breakdown.education_score
        evaluation.projects_score = score_breakdown.projects_score
        evaluation.certifications_score = score_breakdown.certifications_score
        evaluation.verdict = score_breakdown.verdict.value
        evaluation.matched_skills = [skill.dict() for skill in score_breakdown.matched_skills]
        evaluation.missing_skills = score_breakdown.missing_skills
        evaluation.feedback = feedback_data['overall_assessment']
        evaluation.suggestions = feedback_data['actionable_suggestions']
        
        db.commit()
        db.refresh(evaluation)
        
        logger.info(f"Regenerated evaluation {evaluation_id}")
        return evaluation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error regenerating evaluation {evaluation_id}: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/statistics/job/{job_id}")
async def get_job_evaluation_statistics(job_id: int, db: Session = Depends(get_db)):
    """Get evaluation statistics for a job."""
    try:
        # Validate job exists
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        evaluations = db.query(Evaluation).filter(Evaluation.job_id == job_id).all()
        
        if not evaluations:
            return {
                "job_id": job_id,
                "total_evaluations": 0,
                "statistics": {}
            }
        
        # Calculate statistics
        scores = [eval.overall_score for eval in evaluations]
        verdicts = [eval.verdict for eval in evaluations]
        
        statistics = {
            "total_evaluations": len(evaluations),
            "average_score": sum(scores) / len(scores),
            "min_score": min(scores),
            "max_score": max(scores),
            "verdict_distribution": {
                "High": verdicts.count("High"),
                "Medium": verdicts.count("Medium"),
                "Low": verdicts.count("Low")
            },
            "score_ranges": {
                "90-100": len([s for s in scores if s >= 90]),
                "80-89": len([s for s in scores if 80 <= s < 90]),
                "70-79": len([s for s in scores if 70 <= s < 80]),
                "60-69": len([s for s in scores if 60 <= s < 70]),
                "50-59": len([s for s in scores if 50 <= s < 60]),
                "below-50": len([s for s in scores if s < 50])
            }
        }
        
        return {
            "job_id": job_id,
            "job_title": job.title,
            "statistics": statistics
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting statistics for job {job_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))