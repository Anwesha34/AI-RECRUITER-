# AI Recruiter

Full-stack AI career workspace for resume parsing, evidence-backed job matching, personalized recruiter outreach generation, job discovery, application tracking, interview practice, and career analytics.

![AI Recruiter theme](frontend/public/images/recruiter-sunset-hero.png)

## Features

- **Authentication & Workspace Isolation:** JWT-based signup/login, session persistence, and per-user data ownership across all routes.
- **PDF Resume Upload & AI Parsing:** Extracts text from text-based PDFs with PyMuPDF and structures skills, experience, education, projects, and source evidence with Google Gemini (`gemini-2.5-flash`).
- **Profile Review & Career Intelligence:** Review and edit parsed resume sections, save approved resume snapshots, run ATS parseability checks, and score resume-to-job compatibility.
- **Outreach Studio (`/new-email`) & Drafts (`/drafts/[id]`):** Generate situation- and tone-aware recruiter emails, cover letters, and tailored resumes grounded in your uploaded resume, with hallucination warnings and alignment scores.
- **Smart Job Discovery (`/jobs` & `/jobs/[id]`):** Search remote listings via Himalayas, import jobs by HTTPS URL or manual paste, rank opportunities against saved preferences, and bookmark jobs to your workspace.
- **Application Tracker (`/tracker`):** Manage tracked job applications across workflow stages (`Saved` through `Offer`/`Rejected`/`Withdrawn`), drag-and-drop cards, set follow-up reminders, and track outreach drafts in Kanban or Table view.
- **Interview Practice (`/interviews`):** Practice technical, HR, behavioral, and project-based questions generated from your approved resume and optional target job, with rubric-based AI feedback and history.
- **Career Analytics (`/analytics`) & Settings (`/settings`):** Monitor conversion funnels, interview practice averages, notification preferences, and optional Gmail OAuth integration (disabled by default).

## Tech Stack

- **Frontend:** Next.js 15 (`15.5.29`), React 19, TypeScript, Tailwind CSS, TanStack Query, `@dnd-kit/core`, Recharts, GSAP
- **Backend:** FastAPI, SQLAlchemy, Pydantic Settings, PyJWT, Passlib/bcrypt, PyMuPDF, Google GenAI SDK (`google-genai`), Sentence Transformers, pytest
- **Database:** PostgreSQL / Neon PostgreSQL (with SQL migrations in `backend/migrations/`)

## Project Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── api/          # FastAPI routers (auth, resume, profile, jobs, email, drafts, discovery, applications, interviews, intelligence, analytics, integrations, admin)
│   │   ├── ml/           # Embedding and semantic alignment scoring
│   │   ├── models/       # SQLAlchemy ORM models
│   │   ├── providers/    # Job discovery providers (Himalayas, Jooble)
│   │   ├── schemas/      # Pydantic request/response schemas
│   │   └── services/     # Resume parser, Gemini client, verification, application workflow, interview engine
│   ├── migrations/       # Additive SQL migrations
│   └── tests/            # Backend pytest test suite
├── frontend/
│   ├── app/              # Next.js App Router pages
│   ├── components/       # UI and feature components
│   ├── hooks/            # Auth & state hooks
│   ├── lib/              # API client, presenters, utilities
│   └── types/            # Shared TypeScript contracts
├── .env.example          # Backend environment template
└── DEPLOYMENT.md         # Deployment & migration guidance
```

## Local Development Setup

### Prerequisites

- **Python 3.11+**
- **Node.js 20+** and **npm**
- **PostgreSQL / Neon database URL**
- **Google Gemini API key** (`LLM_API_KEY`)

### 1. Backend Setup

```powershell
Copy-Item .env.example backend\.env
cd backend
python -m venv .venv311
.\.venv311\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

Fill in `backend/.env` with your `DATABASE_URL`, `JWT_SECRET_KEY` (at least 32 bytes), `LLM_API_KEY`, and optional `HIMALAYAS_API_KEY` / feature flags (`ENABLE_CAREER_INTELLIGENCE`, `ENABLE_JOB_DISCOVERY`, `ENABLE_ADVANCED_FEATURES`).

Start the FastAPI backend:

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8002
```

- API base URL: `http://127.0.0.1:8002`
- Interactive API docs: `http://127.0.0.1:8002/docs`

### 2. Frontend Setup

In a second terminal:

```powershell
Copy-Item frontend\.env.example frontend\.env.local
cd frontend
npm ci
npx next dev -H 127.0.0.1 -p 3000
```

- Web app URL: `http://127.0.0.1:3000`

*(Note for Windows PowerShell: using `npx next dev -H 127.0.0.1 -p 3000` avoids npm/PowerShell stripping `--` flags.)*

## Running Tests & Checks

```powershell
# Backend tests
cd backend
.\.venv311\Scripts\python.exe -m pytest tests -q

# Frontend checks
cd ..\frontend
npx tsc --noEmit --incremental false
npm run lint
npm run build
```

## Security & Configuration Notes

- Local `.env`, `.env.local`, virtual environments (`.venv/`, `.venv311/`), databases, and build caches are excluded by `.gitignore`.
- Do not place API keys, database URLs, or secrets in `NEXT_PUBLIC_*` variables.
- Gmail OAuth (`ENABLE_GMAIL=false` by default) and external job search keys stay server-side only.
