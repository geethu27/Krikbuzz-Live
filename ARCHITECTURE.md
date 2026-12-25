# Krikbuzz Live — System Architecture

## 1. System Architecture Diagram

```mermaid
flowchart LR
    Client["React + Vite Client\n(Tailwind CSS, MatchContext)"]
    REST["FastAPI REST API\n(/api/*)"]
    WS["FastAPI WebSocket\n(/ws?matchId=demo&since=N)"]
    Sim["Async Ball Simulator\n(3s interval state machine)"]
    DB[("PostgreSQL / SQLAlchemy\n(Alembic Migrations)")]
    AI["AI Service Module\n(Gemini + Deterministic Fallbacks)"]

    Client -- "HTTPS / JSON (Bearer JWT)" --> REST
    Client <-- "WS Replay + Live Events" --> WS
    REST --> DB
    WS --> DB
    Sim -- "Persist Ball & Score Overs" --> DB
    Sim -- "Immediate Broadcast" --> WS
    Sim -. "Async Task (Non-Blocking)" .-> AI
    AI -- "Save Commentary & Broadcast" --> WS
    REST -- "Grounded Facts / Moderation" --> AI
```

---

## 2. Frontend & Backend Communication

- **Initial Hydration**: On mount, `MatchContext` fetches `GET /api/matches/demo`, `GET /api/matches/demo/balls?since=0`, and `GET /api/matches/demo/chat` to populate the scoreboard, delivery history, and chat.
- **Real-Time Stream**: `MatchContext` opens a native WebSocket to `/ws?matchId=demo&since={lastSeq}`.
- **Authentication**: `AuthContext` stores the JWT returned by `/api/auth/login` or `/api/auth/signup` and attaches `Authorization: Bearer <token>` via an Axios request interceptor.

---

## 3. Database Schema

1. **`users`**: `id` (PK), `name`, `email` (unique, indexed), `password_hash` (Argon2), `role` (`fan` | `admin`), `created_at`.
2. **`matches`**: `id` (PK, e.g. `demo`), `team_a`, `team_b`, `batting_team`, `status`, `current_innings`, `total_runs`, `wickets`, `legal_balls`, `first_innings_*`, `target_runs`, `current_striker`, `non_striker`, `current_bowler`, `result_summary`, `created_at`.
3. **`balls`**: `id` (PK), `match_id` (FK), `seq` (unique per match), `innings`, `over_number`, `ball_number`, `batter`, `bowler`, `batter_runs`, `extras`, `extra_type`, `total_runs`, `is_wicket`, `is_legal`, `commentary`, `created_at`.
4. **`predictions`**: `id` (PK), `user_id` (FK), `match_id` (FK), `innings`, `over_number`, `bucket`, `points`, `status`, `created_at`. Unique constraint on `(user_id, match_id, innings, over_number)`.
5. **`chat_messages`**: `id` (PK), `user_id` (FK), `match_id` (FK), `text`, `created_at`.

---

## 4. WebSocket Architecture & Reconnection Workflow

To guarantee **zero missed deliveries** and **zero duplicates** during network drops:

1. **Client Disconnects**: Client retains `lastSeqRef.current` (highest `seq` processed) and `seenSeqsRef.current` (deduplication set).
2. **Client Reconnects**: Connects to `/ws?matchId=demo&since={lastSeq}` with exponential backoff (`1s -> 2s -> 4s -> 10s`).
3. **Server Replay-to-Live Handoff** (`ConnectionManager` in `backend/app/websockets/manager.py`):
   - Registers the new socket in `replaying = True` mode *before* querying the database.
   - Any live ball broadcast while the DB query is running is appended to the client's `buffer`.
   - Server sends all DB balls with `seq > since` in ascending `seq` order.
   - Under `asyncio.Lock`, server flushes buffered events with `seq > last_sent_seq` and flips `replaying = False`.
4. **Multi-Instance Readiness**: `ConnectionManager.broadcast()` is isolated behind a single publish method so a Redis Pub/Sub adapter can be added when scaling horizontally across multiple Uvicorn workers.

---

## 5. Prediction Scoring Logic

- **Buckets**: `0-5`, `6-10`, `11+`.
- **Locking**: Predictions are rejected (`HTTP 400`) if any delivery (legal or extra) has already been recorded for `(match_id, innings, over_number)`, or if the innings/match has progressed past that over.
- **Scoring**: Triggered automatically inside `BallSimulator.step_match()` when `is_legal` is True and `legal_balls % 6 == 0`:
  - Exact bucket match: **10 points**
  - Adjacent bucket (`0-5` <-> `6-10`, `6-10` <-> `11+`): **3 points**
  - Non-adjacent: **0 points**

---

## 6. AI Architecture & Guardrails

- **Commentary**: Triggered via `asyncio.create_task()` *after* the ball is committed and broadcast over WebSocket, ensuring AI latency never delays live scoreboards.
- **Chat Moderation**: Rate limiting (`5 messages / 10s`) runs before moderation. Abusive messages are rejected with `HTTP 422` and never stored or broadcast.
- **Ask the Match**: `compute_match_facts()` aggregates verified stats directly from PostgreSQL. Only structured JSON facts (no user PII) are sent to Gemini, and `_response_numbers_are_grounded()` verifies that every numeric value in Gemini's output exists in the retrieved facts before returning it.

---

## 7. Technology Trade-Offs

- **In-Memory Rate Limiter & Single-Instance WS Manager**: Simple, zero-dependency, and fast for a single FastAPI process; can be swapped to Redis for multi-worker horizontal scaling.
- **SQLite Fallback alongside PostgreSQL + Alembic**: Allows instant local evaluation without a running Postgres daemon while keeping full PostgreSQL + Alembic compatibility in production.
