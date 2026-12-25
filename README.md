# Krikbuzz Live — Every Ball. Every Moment. Live.

A real-time cricket match centre where fans follow live ball-by-ball updates, read AI-generated commentary, predict upcoming overs, compete on a live leaderboard, chat in a moderated Fan Zone, and ask a data-grounded AI assistant about the match.

---

## Features

- **Always-Live Demo Match (`demo`)**: Asynchronous ball simulator generating realistic T20 deliveries every 3 seconds with proper cricket scoring rules (wides, no-balls, wickets, strike rotation, bowler changes, innings progression).
- **Sub-Second WebSocket Streaming & Replay**: `/ws?matchId=demo&since={seq}` replays all missed balls after `since` and hands off seamlessly to live broadcasts without duplicates or dropped events.
- **AI Cricket Commentary**: Non-blocking background Gemini commentary generation per delivery with deterministic fallback if `GEMINI_API_KEY` is not configured.
- **Over-by-Over Prediction Centre**: Predict `0-5`, `6-10`, or `11+` runs before an over starts; predictions lock on the first delivery and auto-score on over completion (`10` pts exact, `3` pts adjacent, `0` pts otherwise).
- **Live Leaderboard**: Real-time rankings with top-3 podium cards, accuracy percentages, and current-user highlighting.
- **Moderated Fan Zone**: Real-time WebSocket fan chat protected by a sliding-window rate limiter (max 5 messages per 10 seconds per user, HTTP 429) and AI content moderation (HTTP 422 on abusive content).
- **Ask the Match — Grounded AI Assistant**: Answers user questions strictly from verified PostgreSQL/SQLAlchemy match statistics with numeric grounding validation.
- **Role-Based Access Control & Admin Dashboard**: Argon2 password hashing, JWT Bearer auth, and admin-only simulator controls (`POST /api/matches/{id}/simulate`, `GET /api/admin/status`).

---

## Technology Stack

- **Frontend**: React 19, Vite, Tailwind CSS v4, React Router, Lucide React, Axios, Native WebSocket API, Vitest + React Testing Library
- **Backend**: Python, FastAPI, Uvicorn, SQLAlchemy 2, Alembic, Pydantic v2, PyJWT, Argon2 (`argon2-cffi`), Native FastAPI WebSockets
- **Database**: PostgreSQL (`psycopg` v3 + Alembic migrations); SQLite fallback for local development when PostgreSQL is not running
- **AI**: Google Gemini API (`google-genai`) with clearly documented deterministic fallbacks
- **Testing**: Pytest, HTTPX, Vitest

---

## Project Screenshots

> Add screenshots of the running application here after capturing from your browser:
> - Live Match Dashboard & Ball-by-Ball Commentary
> - Prediction Centre & Live Leaderboard
> - Fan Zone Chat & Ask the Match AI Assistant
> - Admin Control Centre

---

## Folder Structure

```text
Krikbuzz Live/
├── backend/
│   ├── alembic/                  # Alembic database migrations
│   ├── app/
│   │   ├── ai/                   # Gemini client, commentary, moderation, grounded Q&A
│   │   ├── api/                  # FastAPI route handlers
│   │   ├── core/                 # Config, logging, Argon2 & JWT security
│   │   ├── database/             # SQLAlchemy engine, Base, session dependency
│   │   ├── models/               # User, Match, Ball, Prediction, ChatMessage
│   │   ├── schemas/              # Pydantic request/response contracts
│   │   ├── services/             # Auth, match aggregation, predictions, rate limiter
│   │   ├── simulator/            # Cricket rules & async ball simulator state machine
│   │   ├── websockets/           # ConnectionManager & /ws endpoint
│   │   └── main.py               # FastAPI app & lifespan
│   ├── tests/                    # Pytest integration & unit test suite
│   ├── alembic.ini
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/           # AppLayout, ScoreboardCard, CommentaryFeed, etc.
│   │   ├── context/              # AuthContext, MatchContext (WebSocket + replay)
│   │   ├── pages/                # Home, LiveMatch, Predictions, Leaderboard, FanZone, AskAI, Profile, Admin, Auth
│   │   ├── services/             # Axios API client & WS URL builder
│   │   ├── test/                 # Vitest component & integration tests
│   │   └── utils/                # Cricket formatting & ball badge helpers
│   ├── package.json
│   └── vite.config.js
├── .env.example
├── .gitignore
├── ARCHITECTURE.md
└── README.md
```

---

## Installation & Setup

### 1. Environment Variables

Copy `.env.example` to `.env` in the repository root and update values as needed:

```bash
cp .env.example .env
```

Key variables:
- `DATABASE_URL`: PostgreSQL connection string (e.g., `postgresql+psycopg://postgres:postgres@localhost:5432/krikbuzz_live`). If omitted locally, the backend uses `sqlite:///./backend/krikbuzz_live.db`.
- `JWT_SECRET_KEY`: Long random secret for signing JWTs.
- `ADMIN_EMAIL`, `ADMIN_PASSWORD`, `ADMIN_NAME`: Controlled admin account seeded on startup (never selectable via public signup).
- `GEMINI_API_KEY`: Optional Google Gemini API key. If omitted or placeholder, deterministic fallbacks are used for commentary, moderation, and Q&A.
- `SIMULATOR_INTERVAL_SECONDS`: Delivery interval in seconds (default `3.0`).

### 2. Backend Setup & Database Migrations

```bash
cd backend
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Deploying to Vercel

1. **Backend (Persistent Host — Render / Railway / Fly.io)**:
   - Because Krikbuzz Live runs a continuous 3-second ball simulator and persistent WebSockets (`/ws`), deploy `backend/` (using [backend/Dockerfile](file:///c:/Users/geeth/OneDrive/Desktop/Krikbuzz%20Live/backend/Dockerfile)) to a persistent container host with a PostgreSQL database.
   - Set `DATABASE_URL`, `JWT_SECRET_KEY`, `ADMIN_EMAIL`, `ADMIN_PASSWORD`, and optional `GEMINI_API_KEY`.
   - `CORS_ORIGIN_REGEX` defaults to `https://.*\.vercel\.app`, allowing your Vercel frontend automatically.
2. **Frontend (Vercel)**:
   - Import the repository into Vercel (the root [vercel.json](file:///c:/Users/geeth/OneDrive/Desktop/Krikbuzz%20Live/vercel.json) builds `frontend/` and configures React Router SPA rewrites).
   - Set `VITE_API_BASE_URL` in Vercel Project Settings → Environment Variables to your backend URL (e.g., `https://your-backend.onrender.com`). `VITE_WS_BASE_URL` is automatically derived as `wss://...` if omitted.

---

## Test Commands

### Backend (Pytest)

```bash
cd backend
.venv\Scripts\pytest.exe -v
```

### Frontend (Vitest)

```bash
cd frontend
npm test
```

---

## Test Logins

- **Admin Account** (seeded automatically from `.env` / defaults):
  - Email: `admin@krikbuzz.live`
  - Password: `AdminPass123!` (or your configured `ADMIN_PASSWORD`)
- **Fan Account**:
  - Register any new account via `/signup` (`POST /api/auth/signup`); all public registrations receive the `fan` role.

---

## API Documentation

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/health` | Public | Health check (`{"status": "ok"}`) |
| `POST` | `/api/auth/signup` | Public | Register a `fan` user |
| `POST` | `/api/auth/login` | Public | Authenticate and receive JWT |
| `GET` | `/api/auth/me` | Bearer | Get current user profile |
| `GET` | `/api/matches` | Public | List matches (includes `demo`) |
| `GET` | `/api/matches/{id}` | Public | Full live scoreboard |
| `GET` | `/api/matches/{id}/balls?since={seq}` | Public | Ball replay after `seq` |
| `WS` | `/ws?matchId={id}&since={seq}` | Public | Replay missed balls + live stream |
| `POST` | `/api/matches/{id}/predictions` | Bearer | Submit over prediction (`0-5`, `6-10`, `11+`) |
| `GET` | `/api/matches/{id}/predictions` | Bearer | List current user's predictions |
| `GET` | `/api/matches/{id}/leaderboard` | Public | Ranked match leaderboard |
| `GET` | `/api/matches/{id}/chat` | Public | Recent moderated chat messages |
| `POST` | `/api/matches/{id}/chat` | Bearer | Post chat message (rate-limited + moderated) |
| `POST` | `/api/matches/{id}/ask` | Public | Grounded AI Q&A |
| `POST` | `/api/matches/{id}/simulate` | Admin | Manually trigger one delivery |
| `GET` | `/api/admin/status` | Admin | Simulator & system diagnostics |

Interactive OpenAPI docs are available at `http://localhost:8000/docs`.

---

## Feature Completion Status

- [x] Landing / Home Page with live demo match card
- [x] Fan Signup, Login, Password Visibility Toggle, JWT + Argon2 + RBAC
- [x] Live Match Dashboard with WebSocket status (`Connected`, `Reconnecting`, `Offline`)
- [x] Ball-by-Ball Commentary Feed with non-blocking AI commentary
- [x] Prediction Centre with over locking, duplicate prevention, and auto-scoring
- [x] Live Leaderboard with top-3 podium and user highlighting
- [x] Fan Zone live chat with 5/10s rate limiting and AI moderation (HTTP 422)
- [x] Ask the Match grounded AI Q&A
- [x] Admin Dashboard with manual simulator trigger & system health
- [x] Pytest & Vitest automated test suites

---

## AI Tools Usage Log

- **Google Gemini (`google-genai`)**: Used at runtime for single-delivery cricket commentary, chat content moderation, and natural-language match Q&A grounded in SQLAlchemy database queries. Deterministic fallbacks are implemented for offline/unconfigured environments.
- **Antigravity AI Coding Assistant**: Used during development for full-stack scaffolding, modular backend/frontend implementation, test authoring, and documentation.
