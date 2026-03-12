# Supply Chain Attack Early Warning System

A **real-time threat detection platform** that monitors software dependency registries (PyPI, npm, and others) for malicious package releases, supply chain attacks, and suspicious version changes — before they reach your production systems.

---

## Overview

Modern software supply chain attacks exploit trusted package registries to distribute malware at scale. This system continuously polls registries, applies a multi-signal risk engine, and raises prioritised alerts so security teams can act before a malicious dependency propagates downstream.

**Key capabilities:**

| Capability | Detail |
|---|---|
| Registry polling | Scheduled scans of PyPI, npm (pluggable to Maven, NuGet, etc.) |
| Risk scoring | 0.0–1.0 composite score from 6 independent heuristic signals |
| Dependency graph | NetworkX DiGraph — blast radius + betweenness centrality |
| Alert pipeline | CRITICAL / HIGH / MEDIUM / LOW alerts with acknowledgement workflow |
| REST API | FastAPI with OpenAPI docs at `/docs` |
| React dashboard | Live alert feed, package management, scan timeline charts |

**Heuristic signals detected:**
- Install hooks in package metadata (`postinstall`, `setup.py` scripts)
- New or unknown maintainer publishing a release (account takeover indicator)
- Rapid successive version bumps (< 1 hour apart)
- SHA-256 checksum mismatch for an existing version tag (artifact tampering)
- Missing source repository link
- Typosquatting against popular packages (edit-distance analysis)

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend API | Python 3.12, FastAPI, Uvicorn |
| ORM / Migrations | SQLAlchemy 2 (async), Alembic |
| Database | PostgreSQL 16 |
| Graph Analysis | NetworkX |
| HTTP client | httpx (async), requests (sync utilities) |
| Frontend | React 18, Vite, React Query, Recharts |
| Containerisation | Docker, Docker Compose |

---

## Installation

### Prerequisites

- Python 3.12+
- Node.js 20+
- PostgreSQL 16 (or Docker)
- Git

### 1 — Clone the repository

```bash
git clone https://github.com/your-org/supply-chain-ews.git
cd supply-chain-ews
```

### 2 — Create and activate a virtual environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3 — Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4 — Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set at minimum:

```ini
DATABASE_URL=postgresql+asyncpg://postgres:<password>@localhost:5432/supply_chain
DATABASE_SYNC_URL=postgresql://postgres:<password>@localhost:5432/supply_chain
SECRET_KEY=<generate with: python -c "import secrets; print(secrets.token_hex(32))">
```

### 5 — Create the database and run migrations

```bash
# Create the database (if it doesn't exist yet)
psql -U postgres -c "CREATE DATABASE supply_chain;"

# Apply all schema migrations
alembic upgrade head
```

### 6 — Install frontend dependencies

```bash
cd frontend
npm install
cd ..
```

---

## Running the System

### Option A — Run services individually

**Start the backend API:**

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

API is available at `http://localhost:8000`  
Interactive API docs: `http://localhost:8000/docs`

**Start the frontend dev server:**

```bash
cd frontend
npm run dev
```

Dashboard available at `http://localhost:3000`

---

### Option B — Docker Compose (all services at once)

```bash
docker compose up --build
```

This starts **PostgreSQL**, the **FastAPI backend**, and the **React frontend** as separate containers. No local Python or Node installation required.

```
Service       URL
──────────────────────────────────
Backend API   http://localhost:8000
API Docs      http://localhost:8000/docs
Frontend      http://localhost:3000
PostgreSQL    localhost:5432
```

---

## Running Tests

```bash
pytest
```

Tests use an **in-memory SQLite database** and `httpx.MockTransport` — no live network calls or running PostgreSQL instance required.

```bash
# Run with coverage report
pytest --cov=app --cov-report=term-missing
```

---

## Example System Workflow

The following describes a complete end-to-end detection cycle:

```
1. REGISTER PACKAGE
   POST /api/v1/packages/
   Body: { "name": "requests", "ecosystem": "pypi" }
   → Package added to monitoring list

2. SCHEDULED SCAN (every SCAN_INTERVAL_MINUTES)
   scheduler.py polls PyPI JSON API for "requests"
   → Retrieves latest release metadata (version, checksum, maintainers, install hooks)

3. METADATA PIPELINE
   fetcher.py  → downloads raw JSON from pypi.org
   parser.py   → extracts author, dependencies, scripts, checksum
   normalizer.py → converts to canonical NormalizedPackageMeta schema

4. RISK ENGINE
   heuristics.py evaluates 6 independent signals:
     ✓ install_hook     → 0.40 penalty if postinstall script present
     ✓ new_maintainer   → 0.50 penalty if unrecognised publisher
     ✓ rapid_bump       → 0.35 penalty if release < 1 hr after previous
     ✓ checksum_mismatch→ 0.90 penalty if SHA-256 differs for same tag
     ✓ missing_repo     → 0.15 penalty if no source repository linked
     ✓ typosquatting    → 0.60 penalty if name ≈ popular package name

   scoring.py sums penalties → final score clamped to [0.0, 1.0]
   score ≥ 0.80  →  CRITICAL
   score ≥ 0.60  →  HIGH
   score ≥ 0.40  →  MEDIUM
   score ≥ 0.20  →  LOW

5. ALERT CREATED
   analyzer.py writes Alert record to PostgreSQL
   → { severity: "CRITICAL", risk_score: 0.92,
       title: "Suspicious release: requests v2.99.0",
       description: "Triggered signals: checksum_mismatch, new_maintainer" }

6. GRAPH PROPAGATION (NetworkX)
   graph_builder.py queries the dependency graph
   → "requests" has 1,200 downstream dependents
   → betweenness_centrality score flags it as a critical chokepoint

7. OPERATOR RESPONSE
   GET  /api/v1/alerts/?severity=critical   → lists unacknowledged critical alerts
   PATCH /api/v1/alerts/42/acknowledge      → marks alert as reviewed
   React dashboard shows live alert feed and scan timeline charts
```

---

## Environment Variables Reference

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | — | Async PostgreSQL connection string (runtime) |
| `DATABASE_SYNC_URL` | — | Sync PostgreSQL connection string (Alembic) |
| `APP_ENV` | `development` | Environment name |
| `SECRET_KEY` | — | Application secret — **must be changed in production** |
| `SCAN_INTERVAL_MINUTES` | `60` | How often the scheduler polls registries |
| `RISK_ALERT_THRESHOLD` | `0.20` | Minimum score that creates an Alert |
| `RISK_CRITICAL_THRESHOLD` | `0.80` | Score that promotes an alert to CRITICAL |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

---

## Project Structure

```
supply_chain_system/
├── app/
│   ├── main.py              FastAPI app factory
│   ├── api/routes/          HTTP endpoints (packages, alerts, reports, health)
│   ├── models/              SQLAlchemy ORM + Pydantic schemas
│   ├── repositories/        Data access layer
│   ├── scanner/             Registry polling (PyPI, npm) + APScheduler
│   ├── metadata/            Fetch → parse → normalise pipeline
│   ├── risk_engine/         Graph builder, heuristics, scoring, analyzer
│   └── utils/               Logger, SHA-256 hasher, input validators
├── config/                  Settings (pydantic-settings) + DB engine
├── frontend/                React 18 + Vite dashboard
├── tests/                   pytest — API integration + unit tests
├── alembic/                 Database migration scripts
├── docker-compose.yml
├── Dockerfile
└── requirements.txt
```

---

## License

MIT
