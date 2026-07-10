import json
from sqlalchemy import text, select
from app.database import engine, SessionLocal
from app.models import Feedback, Resume

from app.analyzer import _generate_examples


def backfill_examples():
    with engine.begin() as conn:
        # simple select to see if feedback table exists
        res = conn.execute(text("SELECT name FROM sqlite_master WHERE type='table' AND name='feedback'"))
        if res.fetchone() is None:
            print('feedback table does not exist; nothing to backfill')
            return

    session = SessionLocal()
    try:
        feedbacks = session.execute(select(Feedback)).scalars().all()
        updated = 0
        for fb in feedbacks:
            if fb.examples:
                continue
            # fetch resume content
            resume = session.get(Resume, fb.resume_id)
            content = resume.content if resume else ""
            try:
                suggestions = json.loads(fb.suggestions) if fb.suggestions else []
            except Exception:
                suggestions = []
            examples = _generate_examples(suggestions, content)
            fb.examples = json.dumps(examples)
            session.add(fb)
            updated += 1
        session.commit()
        print(f'Backfilled examples for {updated} feedback rows')
    finally:
        session.close()


if __name__ == '__main__':
    backfill_examples()
