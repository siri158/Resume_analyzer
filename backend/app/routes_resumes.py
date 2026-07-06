import json

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analyzer import analyze_resume
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Feedback, Resume, User
from app.schemas import FeedbackRead, ResumeAnalyzeRequest, ResumeRead

router = APIRouter(prefix="/resumes", tags=["resumes"])


def _feedback_to_read(feedback: Feedback) -> FeedbackRead:
    return FeedbackRead(
        id=feedback.id,
        score=feedback.score,
        strengths=json.loads(feedback.strengths),
        suggestions=json.loads(feedback.suggestions),
        created_at=feedback.created_at,
    )


def _resume_to_read(resume: Resume) -> ResumeRead:
    return ResumeRead(
        id=resume.id,
        title=resume.title,
        content=resume.content,
        created_at=resume.created_at,
        feedback=_feedback_to_read(resume.feedback),
    )


@router.post("/analyze", response_model=ResumeRead, status_code=201)
def analyze_and_save_resume(
    payload: ResumeAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResumeRead:
    analysis = analyze_resume(payload.content, payload.target_role, payload.job_description)
    resume = Resume(title=payload.title, content=payload.content, user_id=current_user.id)
    db.add(resume)
    db.flush()

    feedback = Feedback(
        score=int(analysis["score"]),
        strengths=json.dumps(analysis["strengths"]),
        suggestions=json.dumps(analysis["suggestions"]),
        user_id=current_user.id,
        resume_id=resume.id,
    )
    db.add(feedback)
    db.commit()
    db.refresh(resume)
    return _resume_to_read(resume)


@router.get("", response_model=list[ResumeRead])
def list_resume_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ResumeRead]:
    resumes = db.scalars(
        select(Resume).where(Resume.user_id == current_user.id).order_by(Resume.created_at.desc())
    ).all()
    return [_resume_to_read(resume) for resume in resumes]


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Response:
    resume = db.scalar(select(Resume).where(Resume.id == resume_id, Resume.user_id == current_user.id))
    if resume is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")

    db.delete(resume)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
