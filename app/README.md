# URL Shortener – FastAPI + SQLite

A simple URL shortener with a web UI.

## Run locally

```bash
python -m venv .venv
# PowerShell (temporary policy for this window only):
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process
.venv\Scripts\activate

pip install -r requirements.txt
uvicorn app.main:app --reload
