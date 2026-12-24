# BOLNA — Because your brain has 37 tabs open.

Production-ready deployment package for BOLNA, a private-by-default journaling and language-reflection web app.

## Recommended deployment: Render Web Service + Render PostgreSQL

This is the simplest architecture because the FastAPI service serves both the frontend and `/api`. It avoids cross-site cookie problems and does not require a separate frontend account. The site remains online independently of your computer and users can access the same account from multiple devices.

### Deploy
1. Put this repository in GitHub/GitLab.
2. In Render, choose **New > Blueprint** and select the repository. `render.yaml` creates the web service and PostgreSQL database.
3. Before production use, choose a PostgreSQL plan whose retention/backups meet your needs. Do not rely on an ephemeral filesystem for journal data.
4. Render supplies `DATABASE_URL`. Keep `ENVIRONMENT=production`, `COOKIE_SECURE=true`, and `COOKIE_SAMESITE=lax`.
5. Run the migration once from a Render Shell: `alembic upgrade head`.
6. Verify `https://<service>.onrender.com/api/health` returns `database: connected`, then register a test account, create an entry, log out/in, and verify it remains.

### Build/start
- Build: `pip install -r requirements.txt`
- Start: `gunicorn -k uvicorn.workers.UvicornWorker -w 2 -b 0.0.0.0:$PORT backend.main:app`
- Health: `/api/health`

## Environment variables
- `DATABASE_URL` — PostgreSQL URL, e.g. `postgresql+psycopg://...`; required in production.
- `ENVIRONMENT=production` — disables interactive API docs.
- `COOKIE_SECURE=true` — session cookie only over HTTPS.
- `COOKIE_SAMESITE=lax` — recommended for same-origin frontend/API.
- `SESSION_DAYS=14` — session lifetime.
- `CORS_ORIGINS` — only needed for a separately hosted frontend; comma-separated exact HTTPS origins.

No journal text or session token is stored in browser localStorage. Authentication uses a random opaque token in a Secure, HttpOnly cookie; only its SHA-256 hash is stored server-side.

## Optional split frontend (Vercel/Netlify) + API
Set `frontend/config.js` to `window.BOLNA_CONFIG={API_BASE:'https://your-api.example.com'}` and set backend `CORS_ORIGINS` to the exact frontend HTTPS origin. For cross-site cookies set `COOKIE_SAMESITE=none` and keep `COOKIE_SECURE=true`. Same-origin deployment is preferable because browser privacy features increasingly restrict third-party/cross-site cookies.

## Database migrations
```bash
alembic upgrade head
```
Do not run the old SQLite database as production storage. `Base.metadata.create_all()` is retained for developer convenience; Alembic is the production schema history.

## Backups
Use managed PostgreSQL backups/snapshots appropriate to the sensitivity of journal data. Before launch, confirm the provider's current backup retention, restore procedure, region, storage limits, and pricing. Periodically test restoration into a non-production database. Never commit database credentials or backup files.

## Local development
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=sqlite:///./bolna.db
uvicorn backend.main:app --reload --port 8000
```
Open `http://localhost:8000`.

## Verification checklist before calling a deployment live
- `/api/health` is HTTPS and reports database connected.
- Registration/login/logout work.
- Two test accounts cannot read/update/delete each other's entry IDs.
- Create/edit/autosave/delete and analysis work.
- Log out, close browser, reopen, log in: entries persist.
- Log into the same account on a second device: entries match.
- Test current Chrome, Safari, Firefox and Edge plus iOS Safari and Android Chrome.
- Test 320px mobile, tablet and desktop widths; keyboard navigation and long journal entries.
- Confirm provider backups and alerts.

Automated unit/API checks can verify application logic, but true Safari/iOS/Android and public HTTPS verification must be performed against the deployed URL on those browsers/devices. Do not treat a local test as proof of public deployment.

## Free/low-cost hosting warning
Hosting-provider free tiers and limits change. Free services may sleep when idle, have limited compute/database retention, or omit backups; NLP requests can also exceed small-instance CPU/RAM limits. Check the provider's current pricing immediately before deployment. For real private journals, use a persistent database tier with a backup/restore policy you accept.

## Current NLP scope
The application performs deterministic lexical, psycholinguistic, syntactic and negation-aware emotional-expression analysis. It does not falsely claim clinical inference or a transformer model that is not installed. Language insights are estimates, not medical or psychological diagnoses.
