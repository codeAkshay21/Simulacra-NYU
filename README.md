# Simulacra NYU

### Test a campus decision on a simulated student body before real students live with it.

Staff, administrators and student government describe a proposed change to a campus
facility or policy (housing rates, dining hours, library access, lab fees, attendance
rules...). Simulacra NYU plays it out over a 12-week semester on a map of the campus:
fictional students hear about it, talk about it, change their routines, seek help, rally
and recover. At the end you get an equity breakdown showing which student groups are hit
hardest, what students are saying, and suggested mitigations.

It is a foresight and consultation aid, not a prediction. All students are fictional and
all impact values are illustrative.

## Campuses

| Campus | `campus_id` | Map |
|---|---|---|
| Tandon | `nyu_tandon` | MetroTech Center, Downtown Brooklyn |
| Washington Square (incl. Stern) | `nyu_wsq` | Washington Square Park, Greenwich Village |
| Abu Dhabi | `nyu_abu_dhabi` | Saadiyat Island |
| Shanghai | `nyu_shanghai` | Qiantan, Pudong |

Maps are stylised game layouts, not surveys. Each campus has its own fictional student mix.

## Quick start

**Prerequisites:** Python 3.12+ with [uv](https://docs.astral.sh/uv/), and [Bun](https://bun.sh/).
No database or LLM is needed.

```bash
./run.sh
```

Or run the two halves yourself:

```bash
cd backend && uv run uvicorn main:app --reload --port 8000
cd frontend && bun install && bun dev
```

Open http://localhost:3000. Pick a campus, choose an example decision or write your own,
and press **Run the semester**.

## How it works

1. **Decision → pressure profile.** Example decisions have hand-set profiles
   (`backend/services/campus_sim.py`). Free-text decisions are mapped to a building and
   pressure channels (cost, access, attendance, wellness...) by transparent keyword rules.
2. **Students.** A seeded roster of 10–50 fictional students is drawn from the campus
   population model (`backend/population_models/`), each with circumstances such as
   income, aid, housing, commuting, work hours, disability registration and caregiving.
3. **Semester.** Each week, awareness spreads first-hand, through conversations and through
   the student paper. Each student's six indicators (financial stress, academic risk,
   wellbeing, belonging, trust in admin, intent to leave) move with how hard the decision
   presses on their circumstances. Stances follow bounded-confidence opinion dynamics, and
   stressed students act: they rally, seek help, take extra shifts or drop a class.
4. **Brief.** Indicators roll up into a campus wellbeing index. The equity report flags
   groups whose change is at least 10 points worse than the campus average (groups with
   fewer than 3 students are suppressed).

## Project structure

```
backend/
  main.py                  FastAPI app
  routers/                 /presets (campuses, scenarios, rosters), /campus (maps, runs)
  models/                  campus.py, campus_run.py
  services/                campus_sim.py (engine), campus_map.py (maps), equity.py, population.py
  population_models/       one JSON per campus
  tests/
frontend/src/
  app/campus/page.tsx      the simulator UI
  components/campus/       map and panels
  lib/campusApi.ts, types/campus.ts
NYU_PROJECT.md             full product design
```

## Credits

Forked from [vanshm2703/Simulacra](https://github.com/vanshm2703/Simulacra), an economic
policy simulator built at YHack 2026. Opinion dynamics follow Deffuant bounded confidence
(Peralta et al., 2022). Not affiliated with or endorsed by NYU.
