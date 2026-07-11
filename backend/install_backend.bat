@echo off
cd /d d:\resume_Recommendation\Resume_analyzer\backend
D:\resume_Recommendation\.venv\Scripts\python.exe -m pip install uvicorn[standard] fastapi sqlalchemy python-jose[cryptography] passlib[bcrypt] python-multipart pydantic-settings email-validator pdfplumber scikit-learn reportlab authlib redis rq
