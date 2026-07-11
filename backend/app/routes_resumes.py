import json
from io import BytesIO
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.analyzer import analyze_resume
from app.database import get_db
from app.dependencies import get_current_user
from app.models import Feedback, Resume, User
from app.schemas import FeedbackRead, ResumeAnalyzeRequest, ResumeRead
from app.schemas import FeedbackRead
from app.generator import generate_resume_pdf
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/resumes", tags=["resumes"])


def _feedback_to_read(feedback: Feedback) -> FeedbackRead:
    return FeedbackRead(
        id=feedback.id,
        score=feedback.score,
        strengths=json.loads(feedback.strengths),
        suggestions=json.loads(feedback.suggestions),
        examples=json.loads(getattr(feedback, 'examples', '[]')) if hasattr(feedback, 'examples') else [],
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

    # Generate examples to persist
    try:
        from app.analyzer import _generate_examples

        examples = _generate_examples(analysis.get("suggestions", []), payload.content)
    except Exception:
        examples = []

    feedback = Feedback(
        score=int(analysis["score"]),
        strengths=json.dumps(analysis["strengths"]),
        suggestions=json.dumps(analysis["suggestions"]),
        examples=json.dumps(examples),
        user_id=current_user.id,
        resume_id=resume.id,
    )
    db.add(feedback)
    db.commit()
    db.refresh(resume)
    # Generate examples for the frontend to display (not persisted)
    try:
        from app.analyzer import _generate_examples

        examples = _generate_examples(analysis.get("suggestions", []), payload.content)
    except Exception:
        examples = []

    # Build response object but include examples in the FeedbackRead
    feedback_read = _feedback_to_read(resume.feedback)
    feedback_read.examples = examples
    read = _resume_to_read(resume)
    read.feedback = feedback_read
    return read



@router.post("/preview", response_model=FeedbackRead, status_code=200)
def analyze_preview(payload: ResumeAnalyzeRequest) -> FeedbackRead:
    """Analyze resume content without saving; useful for previewing suggestions."""
    analysis = analyze_resume(payload.content, payload.target_role, payload.job_description)
    try:
        from app.analyzer import _generate_examples

        examples = _generate_examples(analysis.get("suggestions", []), payload.content)
    except Exception:
        examples = []

    return FeedbackRead(
        id=0,
        score=int(analysis["score"]),
        strengths=analysis.get("strengths", []),
        suggestions=analysis.get("suggestions", []),
        examples=examples,
        created_at=datetime.utcnow(),
    )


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



@router.post("/generate", responses={200: {"content": {"application/pdf": {}}}})
def generate_resume(
    payload: ResumeAnalyzeRequest,
    format: str = "ats",
) -> StreamingResponse:
    """Generate a polished resume PDF in the requested format (ats, modern, minimal)."""
    pdf_bytes = generate_resume_pdf(payload.title, payload.content, format)
    return StreamingResponse(BytesIO(pdf_bytes), media_type="application/pdf")
