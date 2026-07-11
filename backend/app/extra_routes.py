from typing import List
import io
import zipfile

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.analyzer import analyze_resume
from app.database import SessionLocal, get_db
from app.dependencies import get_current_user
from app.extractor import extract_text_from_upload
from app.models import Feedback, Resume, User

router = APIRouter()


@router.post("/resumes/upload")
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Upload a single resume (PDF or TXT) and receive immediate analysis."""
    text = extract_text_from_upload(file)
    if not text or len(text.split()) < 20:
        raise HTTPException(status_code=400, detail="Could not extract enough text from the uploaded file.")

    feedback = analyze_resume(text)
    return {"feedback": feedback}


@router.post("/resumes/bulk")
async def bulk_upload(file: UploadFile = File(...)) -> List[dict]:
    """Upload a zip of resumes; returns list of analyses."""
    if not file.filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Please upload a .zip file containing resumes.")
    data = await file.read()
    z = zipfile.ZipFile(io.BytesIO(data))
    results = []
    for name in z.namelist():
        if name.lower().endswith(('.pdf', '.txt', '.md')):
            try:
                blob = z.read(name)
                # naive handling: treat binary as bytes and use extractor
                class F:
                    filename = name
                    file = io.BytesIO(blob)

                text = extract_text_from_upload(F)
                fb = analyze_resume(text)
                results.append({"file": name, "feedback": fb})
            except Exception:
                results.append({"file": name, "error": "failed to process"})
    return results


@router.post("/resumes/export/{resume_id}")
def export_resume_markdown(resume_id: int):
    """Export a saved resume feedback as Markdown."""
    db = SessionLocal()
    try:
        r = db.query(Resume).filter(Resume.id == resume_id).first()
        if not r:
            raise HTTPException(status_code=404, detail="Resume not found")
        fb = r.feedback
        md = [f"# Feedback for {r.title}", "", f"**Score:** {fb.score}", "", "## Strengths", ""]
        md += [f"- {s}" for s in fb.strengths]
        md += ["", "## Suggestions", ""]
        md += [f"- {s}" for s in fb.suggestions]
        md += ["", "## Examples", ""]
        md += [f"- {e}" for e in (fb.examples or [])]
        return {"markdown": "\n".join(md)}
    finally:
        db.close()


@router.post("/resumes/async_analyze")
async def async_analyze(background_tasks: BackgroundTasks, title: str, file: UploadFile = File(...)):
    """Enqueue a background analysis task (uses FastAPI BackgroundTasks as a fallback).
    Returns a simple task token."""
    text = extract_text_from_upload(file)
    if not text:
        raise HTTPException(status_code=400, detail="Could not extract text from file")

    def _job(t, content):
        fb = analyze_resume(content)
        db = SessionLocal()
        try:
            new = Resume(title=t, content=content)
            db.add(new)
            db.flush()
            f = Feedback(score=fb['score'], strengths=fb['strengths'], suggestions=fb['suggestions'], examples=fb.get('examples', []), resume_id=new.id)
            db.add(f)
            db.commit()
        finally:
            db.close()

    token = "bg_" + str(hash(title) & 0xFFFFF)
    background_tasks.add_task(_job, title, text)
    return {"task_token": token}
