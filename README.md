# Blog API

A FastAPI blog backend: posts, username/password login, Google login and email 2FA.

## Configure your secrets

Secrets (JWT key, Google OAuth credentials, SMTP password) live in a local `.env` file that is
**never committed** (it is listed in `.gitignore`). Do not put real secrets in `.env.example`
or in the code.

1. Copy the template:
   - PowerShell: `copy .env.example .env`
   - macOS / Linux / WSL: `cp .env.example .env`
2. Open `.env` and replace each placeholder with your own value:

   | Variable | What to put there |
   |---|---|
   | `JWT_SECRET_KEY` | A long random string, e.g. `python -c "import secrets; print(secrets.token_urlsafe(64))"` |
   | `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | From Google Cloud Console → APIs & Services → Credentials |
   | `SMTP_EMAIL` / `SMTP_PASSWORD` | Your Gmail address and a Gmail App Password (not your normal password) |

3. Never commit `.env`. If a secret is ever committed or pasted somewhere public, rotate it
   immediately, because deleting it in a later commit does not remove it from git history.

## Run it

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then fill in your secrets (see "Configure your secrets")
uvicorn app.main:app --reload
```
OR

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env      # then fill in your secrets
python run_system.py
```

Open http://localhost:8000/docs to try every endpoint. Get a token from `POST /login/`,
click **Authorize**, and paste it in. Data is stored in `blog.db` (SQLite) in the project root.

## Check it

```powershell
pytest            # tests use an in-memory database, never blog.db
```

## Project layout

Code is grouped by **feature**, and every feature has the same layers inside:

```
app/
  main.py          creates the app and wires in the routers
  models.py        imports every ORM model so SQLAlchemy can find them
  core/            shared infrastructure, no business logic
    config.py        settings from environment variables / .env
    database.py      engine, session, Base, get_db
    security.py      password hashing and JWTs
    exceptions.py    AppError base classes + the handler that turns them into responses
    email.py         SMTP sending
  users/           models.py, schemas.py, service.py
  auth/            login, Google OAuth, 2FA, and the get_current_user / require_roles dependencies
  posts/           router.py, schemas.py, service.py, models.py, exceptions.py
tests/
```

| File | Its one job | Must not |
|---|---|---|
| `router.py` | Turn HTTP into a service call and the result back into HTTP | Query the database or hold business rules |
| `schemas.py` | Pydantic DTOs: what clients send and receive | Touch the database |
| `service.py` | Business rules; reads and writes through the session | Know about HTTP (no `HTTPException`) |
| `models.py` | SQLAlchemy tables | Import services or routers |
| `exceptions.py` | Errors the service raises, each with its HTTP status | |

Dependencies point one way: `posts -> auth -> users -> core`, and inside a feature
`router -> dependencies -> service -> schemas/models`.
