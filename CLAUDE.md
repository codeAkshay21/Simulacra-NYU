# VoxU (Voice of NYU) — Agent Instructions

Campus decision simulator: staff pick an NYU campus and a decision, and fictional students
react over a simulated semester on a campus map.

## Package Managers
- **Frontend**: Bun — `bun install`, `bun dev`, `bun run build`
- **Backend**: uv — `uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000`

## Commands
| Task | Command |
|------|---------|
| Lint | `cd frontend && bun lint` |
| Format | `cd frontend && bun format` |
| Backend tests | `cd backend && uv run pytest` |
| Backend types | `cd backend && uv run basedpyright main.py routers services models` |

## Key Conventions
- **Linting**: Biome 2.2.0 — not ESLint. Rules live in `frontend/biome.json`
- **Next.js 16**: has breaking changes — read `node_modules/next/dist/docs/` before using unfamiliar APIs
- **No database or LLM**: the simulation engine is deterministic and seeded (`backend/services/campus_sim.py`)
- **Campuses**: each map in `backend/services/campus_map.py` must fill every facility role
  exactly once; add a matching `backend/population_models/<campus_id>.json`

## Environment Variables
```
ALLOWED_ORIGINS=http://localhost:3000     # backend CORS
NEXT_PUBLIC_API_URL=http://localhost:8000 # frontend → backend
```

## Project Layout
```
frontend/src/
  app/campus/          # simulator page (/ redirects here)
  components/campus/   # CampusMap, CampusPanels
  lib/campusApi.ts     # API client
  types/campus.ts      # types mirroring backend models
backend/
  routers/             # scenarios.py (/presets), campus.py (/campus)
  models/              # campus.py, campus_run.py
  services/            # campus_sim, campus_map, equity, population, names
  population_models/   # one JSON per campus
```
