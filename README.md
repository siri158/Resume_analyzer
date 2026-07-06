# Resume Analyzer

A student-focused resume analyzer built with FastAPI, TypeScript, JWT authentication, and SQL storage.

## Features

- Student registration and login with JWT bearer tokens
- Local SQLite storage by default, with PostgreSQL support through `DATABASE_URL`
- Resume analysis endpoint with score, strengths, and improvement suggestions
- TypeScript React frontend for submitting resumes and reviewing previous feedback

## Run Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`.

The default database is a local SQLite file at `backend/resume_analyzer.db`. To use PostgreSQL instead, set `DATABASE_URL` in `backend/.env`, for example:

```bash
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/resume_analyzer
```

## Run Frontend

```bash
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173`.

## API

- `POST /auth/register` creates a student account and returns a JWT.
- `POST /auth/login` signs in and returns a JWT.
- `POST /resumes/analyze` analyzes and saves a resume for the signed-in student.
- `GET /resumes` returns the signed-in student's resume analysis history.
