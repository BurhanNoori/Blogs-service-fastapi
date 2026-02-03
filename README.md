# PythonProject

Minimal FastAPI app for blog posts.

Requirements

- Python 3.8+

Quickstart

1. Create and activate a venv:

   python -m venv .venv; .\.venv\Scripts\Activate.ps1

2. Install dependencies:

   pip install -r requirements.txt

3. Start the app:

   python -m uvicorn main:app --reload --port 8000

4. POST /login/ with JSON body {"username":"...","password":"..."} to get a JWT

5. POST /posts/ with JSON body {"title":"...","content":"..."} and header Authorization: Bearer <token>

Run tests:

   pytest -q
