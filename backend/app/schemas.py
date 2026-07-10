from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=255)
    password: str = Field(min_length=8, max_length=128)


class UserRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserRead


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ResumeAnalyzeRequest(BaseModel):
    title: str = Field(default="Untitled Resume", max_length=255)
    content: str = Field(min_length=50)
    target_role: str | None = Field(default=None, max_length=120)
    job_description: str | None = Field(default=None, max_length=6000)


class FeedbackRead(BaseModel):
    id: int
    score: int
    strengths: list[str]
    suggestions: list[str]
    examples: list[str] = []
    created_at: datetime


class ResumeRead(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime
    feedback: FeedbackRead
