# VoxU — Voice of NYU

![VoxU intro: a roaring bobcat in a gold VOXU / NYU frame](docs/images/intro.jpg)

### Test a campus decision on a simulated student body before real students live with it.

**Live app:** https://voxu-nyu.vercel.app · **API:** https://voxu-nyu-api.vercel.app/docs

Staff, administrators and student government describe a proposed change to a campus
facility or policy (housing rates, dining hours, library access, lab fees, attendance
rules...). VoxU plays it out over a simulated semester on a map of the campus: fictional
students hear about it, talk about it, change their routines, seek help, rally and recover.
At the end you get a brief showing which student groups are hit hardest, what students are
saying, and suggested mitigations.

It is a foresight and consultation aid, not a prediction. All students are fictional and
all impact values are illustrative.

## Screenshots

**A semester in progress** — students move around the Tandon map, talk about the decision
and rally on the Commons, while the campus pulse tracks how they feel.

![The simulator mid-semester on the Tandon campus](docs/images/semester.png)

**The decision brief** — who is hit hardest, what students are saying, and suggested
mitigations.

![The end-of-semester decision brief with the equity breakdown](docs/images/brief.png)

**Other campuses** — the same decision played out at NYU Abu Dhabi.

![The simulator on the Abu Dhabi campus](docs/images/abu-dhabi.png)

## Using it

1. Click **▶ Enter VoxU** on the intro screen (or **Skip intro**).
2. Pick a campus in the header.
3. Choose an example decision, or switch to **Write your own** and describe one. You can
   name the affected building with **Facility affected**.
4. Set the number of students (10–50) and a **seed**, then press **▶ Run the semester**.
5. Step through the weeks on the timeline, then open the brief.

**What the seed does:** it's the run's "shuffle number". The same seed with the same
decision always gives the same students and the same semester, so you can share or repeat
a result. Change the seed to see a different, equally plausible student body.

## Campuses

| Campus | `campus_id` | Map |
|---|---|---|
| Tandon | `nyu_tandon` | MetroTech Center, Downtown Brooklyn |
| Washington Square (incl. Stern) | `nyu_wsq` | Washington Square Park, Greenwich Village |
| Abu Dhabi | `nyu_abu_dhabi` | Saadiyat Island |
| Shanghai | `nyu_shanghai` | Qiantan, Pudong |

Maps are stylised game layouts, not surveys. Each campus has its own fictional student mix.

## How it works

No database and no LLM: the engine is deterministic and seeded.

1. **Decision → pressure profile.** Example decisions have hand-set profiles
   (`backend/services/campus_sim.py`). Free-text decisions are mapped to a building and
   pressure channels (cost, access, attendance, wellness...) by transparent keyword rules.
2. **Students.** A seeded roster of 10–50 fictional students is drawn from the campus
   population model (`backend/population_models/`), each with circumstances such as
   income, aid, housing, commuting, work hours, disability registration and caregiving.
3. **Semester (4–16 weeks, default 12).** Each week, awareness spreads first-hand, through
   conversations and through the student paper. Each student's six indicators (financial
   stress, academic risk, wellbeing, belonging, trust in admin, intent to leave) move with
   how hard the decision presses on their circumstances. Stances follow bounded-confidence
   opinion dynamics, and stressed students act: they rally, seek help, take extra shifts or
   drop a class.
4. **Brief.** Indicators roll up into a campus wellbeing index. The equity report flags
   groups whose change is at least 10 points worse than the campus average (groups with
   fewer than 3 students are suppressed).

## Running locally

**Prerequisites:** Python 3.12+ with [uv](https://docs.astral.sh/uv/), and [Bun](https://bun.sh/).

```bash
./run.sh
```

Or run the two halves yourself:

```bash
cd backend && uv run uvicorn main:app --reload --port 8000
cd frontend && bun install && bun dev
```

Open http://localhost:3000. API docs are at http://localhost:8000/docs.

### Environment variables

See `.env.example`.

| Variable | Used by | Default |
|---|---|---|
| `ALLOWED_ORIGINS` | backend CORS, comma-separated | `http://localhost:3000` |
| `NEXT_PUBLIC_API_URL` | frontend, at build time | `http://localhost:8000` |

### Checks

| Task | Command |
|---|---|
| Backend tests | `cd backend && uv run pytest` |
| Backend types | `cd backend && uv run basedpyright main.py routers services models` |
| Frontend lint (Biome) | `cd frontend && bun lint` |
| Frontend format | `cd frontend && bun format` |
| Frontend build | `cd frontend && bun run build` |

## API

| Method | Path | Returns |
|---|---|---|
| GET | `/health` | status |
| GET | `/presets/campuses` | the campuses |
| GET | `/presets/scenarios?campus_id=` | example decisions for a campus |
| GET | `/presets/campuses/{campus_id}/population` | a campus's population model |
| GET | `/campus/maps/{campus_id}` | the campus map |
| POST | `/campus/runs` | a simulated semester (`campus_id`, decision, `count`, `weeks`, `seed`) |

## Intro

The app opens with a 10-second VoxU intro video (`frontend/public/voxu-intro.mp4`): a
bobcat roaring inside a gold VOXU / NYU frame. Browsers only allow sound after a click, so
it starts on a poster frame with **▶ Enter VoxU** (or **Skip intro**); **Skip ▸** or
Escape ends it early. It shows once per browser session, and **▶ Intro** in the header
replays it. To change it, replace the MP4 (and `voxu-intro-poster.jpg`) in
`frontend/public/`. The component is `frontend/src/components/campus/VoxuIntro.tsx`.

## Deployment (Vercel)

Two Vercel projects are connected to this repo:

| Project | Root Directory | URL |
|---|---|---|
| `voxu-nyu` (Next.js) | `frontend` | https://voxu-nyu.vercel.app |
| `voxu-nyu-api` (FastAPI) | `backend` | https://voxu-nyu-api.vercel.app |

Pushes deploy automatically: `main` goes to production, other branches get preview
deployments. To deploy the frontend by hand, run `vercel deploy --prod --yes` from the
**repo root**.

Production environment variables:
`NEXT_PUBLIC_API_URL=https://voxu-nyu-api.vercel.app` on `voxu-nyu`, and
`ALLOWED_ORIGINS=https://voxu-nyu.vercel.app,http://localhost:3000` on `voxu-nyu-api`.

## Project structure

```
backend/
  main.py                  FastAPI app
  routers/                 scenarios.py (/presets), campus.py (/campus)
  models/                  campus.py, campus_run.py
  services/                campus_sim.py (engine), campus_map.py (maps), equity.py,
                           population.py, names.py
  population_models/       one JSON per campus
  tests/
frontend/src/
  app/campus/page.tsx      the simulator UI (/ redirects here)
  components/campus/       CampusMap, CampusPanels, VoxuIntro
  lib/campusApi.ts         API client
  types/campus.ts          types mirroring the backend models
frontend/public/          intro video and poster
docs/images/               README screenshots
NYU_PROJECT.md             full product design
```

### Adding a campus

Add a map to `backend/services/campus_map.py` that fills every facility role (residence,
lectures, library, labs, commons, dining, services, events, studios, transit, offcampus)
exactly once, and a matching `backend/population_models/<campus_id>.json`.

## Credits

Forked from [vanshm2703/Simulacra](https://github.com/vanshm2703/Simulacra), an economic
policy simulator built at YHack 2026. Opinion dynamics follow Deffuant bounded confidence
(Peralta et al., 2022). Not affiliated with or endorsed by NYU.
