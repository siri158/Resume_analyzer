from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import Base, engine
from app.routes_auth import router as auth_router
from app.routes_resumes import router as resumes_router
from app.extra_routes import router as extra_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Resume Analyzer API")

app.add_middleware(
    CORSMiddleware,
    # Allow both configured frontend origin and any localhost/127.0.0.1 origin (any port)
    allow_origins=[settings.frontend_origin, "http://127.0.0.1:5173"],
    allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(resumes_router)
app.include_router(extra_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
