# Project Structure

```
immi-tracker/
│
├── 📄 README.md                      # Main documentation (comprehensive)
├── 📄 QUICKSTART.md                  # 5-minute setup guide
├── 📄 METHODOLOGY.md                 # Data sources & metrics explanation
├── 📄 CONTRIBUTING.md                # How to contribute
├── 📄 PROJECT_SUMMARY.md             # Executive summary & specs
├── 📄 LICENSE                        # MIT License
├── 📄 Makefile                       # Convenience commands
├── 📄 .gitignore                     # Git ignore patterns
├── 📄 .env.example                   # Environment template
├── 📄 docker-compose.yml             # Service orchestration
├── 🚀 demo.sh                        # Full system demo script
│
├── 🐍 backend/                       # FastAPI Backend
│   ├── 📄 Dockerfile                 # Backend container config
│   ├── 📄 requirements.txt           # Python dependencies
│   ├── 📄 .env.example               # Backend env template
│   │
│   ├── 📁 app/                       # Application code
│   │   ├── __init__.py
│   │   ├── main.py                   # API endpoints & routing
│   │   ├── models.py                 # SQLAlchemy database models
│   │   ├── schemas.py                # Pydantic request/response schemas
│   │   ├── database.py               # Database connection & session
│   │   ├── config.py                 # Configuration management
│   │   ├── scheduler.py              # Cron job scheduler
│   │   │
│   │   └── 📁 services/              # Business logic layer
│   │       ├── __init__.py
│   │       ├── analytics.py          # Data analysis & queries
│   │       └── data_export.py        # CSV export logic
│   │
│   ├── 📁 migrations/                # Database migrations
│   │   └── init.sql                  # Initial schema (CREATE TABLE statements)
│   │
│   └── 📁 tests/                     # Test suite
│       ├── __init__.py
│       ├── test_api.py               # API integration tests
│       └── test_ingestion.py         # Data pipeline tests
│
├── 🔄 data_pipeline/                 # Data Ingestion Pipelines
│   ├── __init__.py
│   ├── base_ingester.py              # Base class for all ingesters
│   ├── orchestrator.py               # Pipeline coordinator
│   ├── ircc_processing_times.py     # IRCC processing time ingester
│   ├── ircc_inventory.py             # IRCC backlog ingester
│   ├── landings_monthly.py           # Immigration landings ingester
│   ├── job_vacancies.py              # Job vacancy data ingester
│   └── compute_metrics.py            # Derived metrics calculator
│
└── ⚛️  frontend/                     # React Frontend
    ├── 📄 Dockerfile                 # Frontend container config
    ├── 📄 package.json               # NPM dependencies
    ├── 📄 vite.config.js             # Vite bundler config
    ├── 📄 index.html                 # HTML entry point
    │
    └── 📁 src/                       # Source code
        ├── main.jsx                  # React entry point
        ├── App.jsx                   # Main app component
        ├── index.css                 # Global styles
        ├── api.js                    # API client (axios)
        │
        └── 📁 components/            # React components (4 modules)
            ├── Filters.jsx           # Filter controls
            ├── ProcessingTimesMonitor.jsx    # Module 1: Processing times chart
            ├── BacklogTrendlines.jsx         # Module 2: Backlog area chart
            ├── ShortageMatrix.jsx            # Module 3: Heatmap matrix
            └── ProvinceRankings.jsx          # Module 4: Province rankings
```

## Key Files Explained

### Documentation

| File | Purpose |
|------|---------|
| `README.md` | Comprehensive guide covering architecture, setup, deployment, troubleshooting |
| `QUICKSTART.md` | Get started in 5 minutes - most important for first-time users |
| `METHODOLOGY.md` | Detailed explanation of data sources, metrics, and limitations |
| `CONTRIBUTING.md` | Guidelines for open-source contributors |
| `PROJECT_SUMMARY.md` | Executive overview of what was built and technical specs |
| `LICENSE` | MIT License text |

### Configuration

| File | Purpose |
|------|---------|
| `docker-compose.yml` | Orchestrates all services (postgres, backend, frontend, scheduler) |
| `.env.example` | Template for environment variables |
| `backend/.env.example` | Backend-specific environment template |
| `Makefile` | Convenience commands (make up, make down, make test, etc.) |

### Backend (FastAPI)

| File | Purpose | Lines |
|------|---------|-------|
| `main.py` | API endpoints, CORS, routing | ~280 |
| `models.py` | Database models (SQLAlchemy ORM) | ~180 |
| `schemas.py` | Request/response validation (Pydantic) | ~120 |
| `database.py` | Database connection & session management | ~30 |
| `config.py` | Settings & environment variables | ~50 |
| `scheduler.py` | Daily automated data updates | ~100 |
| `services/analytics.py` | Business logic for data queries | ~400 |
| `services/data_export.py` | CSV export generation | ~150 |

### Database

| File | Purpose | Lines |
|------|---------|-------|
| `migrations/init.sql` | Complete database schema with tables, indexes, views | ~350 |

**Tables Created**:
- `source_runs` - Ingestion run tracking
- `ircc_processing_times` - Processing time data
- `ircc_inventory_monthly` - Application backlog
- `landings_monthly` - Immigration arrivals
- `job_vacancies` - Labour market vacancy data
- `cops_projections` - Occupational forecasts
- `provincial_pnp` - Provincial nominee data
- `derived_metrics` - Computed shortage ratios
- `noc_mappings` - NOC code reference
- `province_mappings` - Province reference

### Data Pipelines

| File | Purpose | Lines |
|------|---------|-------|
| `base_ingester.py` | Abstract base class with retry logic, logging | ~80 |
| `orchestrator.py` | Runs all pipelines in sequence | ~100 |
| `ircc_processing_times.py` | Ingest IRCC processing time data | ~120 |
| `ircc_inventory.py` | Ingest application backlog data | ~100 |
| `landings_monthly.py` | Ingest immigration landings | ~120 |
| `job_vacancies.py` | Ingest job vacancy data | ~130 |
| `compute_metrics.py` | Calculate derived metrics (shortage ratio, etc.) | ~180 |

**Total Pipeline Code**: ~830 lines

### Frontend (React)

| File | Purpose | Lines |
|------|---------|-------|
| `App.jsx` | Main application component, layout | ~80 |
| `api.js` | Axios API client, fetch functions | ~90 |
| `index.css` | Global styles, responsive design | ~550 |
| `components/Filters.jsx` | Filter controls (date, province, program) | ~70 |
| `components/ProcessingTimesMonitor.jsx` | Line chart of processing times | ~110 |
| `components/BacklogTrendlines.jsx` | Stacked area chart of backlog | ~100 |
| `components/ShortageMatrix.jsx` | Heatmap of shortage ratios | ~180 |
| `components/ProvinceRankings.jsx` | Ranked list of provinces | ~120 |

**Total Frontend Code**: ~1,300 lines

### Tests

| File | Purpose | Tests |
|------|---------|-------|
| `tests/test_ingestion.py` | Pipeline ingestion tests | 6 |
| `tests/test_api.py` | API endpoint integration tests | 15 |

**Test Coverage**: Core business logic and API endpoints

### Scripts

| File | Purpose |
|------|---------|
| `demo.sh` | Full system demonstration script |
| `Makefile` | 20+ convenience commands |

## Code Statistics

| Category | Files | Lines of Code |
|----------|-------|---------------|
| Backend Python | 11 | ~1,800 |
| Frontend JS/React | 9 | ~1,300 |
| Database SQL | 1 | ~350 |
| Data Pipelines | 7 | ~830 |
| Tests | 2 | ~400 |
| Documentation | 6 | ~2,000 (prose) |
| Config/Scripts | 6 | ~400 |
| **Total** | **42** | **~7,000** |

## Container Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Compose                          │
│                                                             │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  postgres   │  │   backend    │  │   frontend   │     │
│  │             │  │              │  │              │     │
│  │ PostgreSQL  │◄─┤   FastAPI    │◄─┤    React     │     │
│  │   :5432     │  │    :8000     │  │    :3000     │     │
│  └─────────────┘  └──────┬───────┘  └──────────────┘     │
│                           │                                 │
│                    ┌──────▼───────┐                        │
│                    │  scheduler   │                        │
│                    │              │                        │
│                    │ APScheduler  │                        │
│                    └──────────────┘                        │
│                                                             │
└─────────────────────────────────────────────────────────────┘

External Access:
  • Frontend UI:    http://localhost:3000
  • API Endpoints:  http://localhost:8000
  • API Docs:       http://localhost:8000/docs
  • Database:       localhost:5432
```

## Data Flow

```
┌────────────────┐
│  Data Sources  │  (IRCC, StatsCan, Provincial)
└────────┬───────┘
         │
         ▼
┌────────────────┐
│   Ingesters    │  (5 pipeline modules)
└────────┬───────┘
         │
         ▼
┌────────────────┐
│   PostgreSQL   │  (Normalized tables)
└────────┬───────┘
         │
         ▼
┌────────────────┐
│ Metrics Engine │  (Compute derived metrics)
└────────┬───────┘
         │
         ▼
┌────────────────┐
│   FastAPI      │  (REST endpoints)
└────────┬───────┘
         │
         ▼
┌────────────────┐
│  React Frontend│  (4 visualization modules)
└────────────────┘
```

## Getting Started

1. **First Time**: Start with `QUICKSTART.md`
2. **Development**: See `README.md` and `CONTRIBUTING.md`
3. **Data Details**: Read `METHODOLOGY.md`
4. **Full Demo**: Run `./demo.sh` or `make demo`

## File Count by Type

```
Documentation:  6 files  (README, guides, methodology)
Python:        18 files  (backend, pipelines, tests)
JavaScript:     9 files  (React components, config)
SQL:            1 file   (database schema)
Config:         6 files  (Docker, env, package.json)
Scripts:        2 files  (demo, Makefile)
───────────────────────
Total:         42 files
```

---

**Project**: Immigration Tracker MVP
**Status**: ✅ Complete
**Updated**: November 17, 2024
