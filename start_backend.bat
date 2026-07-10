@echo off
pushd %~dp0backend
if exist .\.venv\Scripts\uvicorn.exe (
  .\.venv\Scripts\uvicorn.exe app.main:app --host 127.0.0.1 --port 8000
) else (
  echo Could not find backend\.venv\Scripts\uvicorn.exe. Activate your venv and run: python -m uvicorn app.main:app --port 8000
)
popd
