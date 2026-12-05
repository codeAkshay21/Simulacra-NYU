# Simulacra NYU — Backend

FastAPI service that runs campus decision simulations. No database or LLM required.

## Run

```sh
uv sync
uv run uvicorn main:app --reload --port 8000   # API docs at http://localhost:8000/docs
uv run pytest                                  # tests
uv run basedpyright main.py routers services models
```

Set `ALLOWED_ORIGINS` (comma-separated) if the frontend is not on `http://localhost:3000`.

## API Endpoints

### Campus presets

Start the backend and try:

```sh
curl http://localhost:8000/presets/campuses
curl http://localhost:8000/presets/scenarios
curl 'http://localhost:8000/presets/campuses/nyu_wsq/population?seed=42&count=25'
```

The roster preview returns 10–50 fictional undergraduates and counts
for overlapping equity groups. Its sampling weights are illustrative and every
indicator starts at a neutral baseline. Reusing the seed and count reproduces the
same roster.

### Campus semester runs

`POST /campus/runs` plays a decision out over a semester (12 weeks by default) on a
stylised campus map. Campuses (`campus_id`): `nyu_tandon` (MetroTech, Brooklyn),
`nyu_wsq` (Washington Square, including Stern), `nyu_abu_dhabi` (Saadiyat Island) and
`nyu_shanghai` (Qiantan). Each map fills the same facility roles (residence, lectures,
library, labs, dining, services, ...), so every preset works on every campus and
`GET /presets/scenarios?campus_id=...` returns them worded with that campus's buildings. It is deterministic per
seed. The frontend at `/campus` replays the run on the map.

```sh
curl http://localhost:8000/campus/maps/nyu_tandon
curl -X POST http://localhost:8000/campus/runs -H 'Content-Type: application/json' \
  -d '{"campus_id": "nyu_wsq", "decision": {"preset_id": "library-overnight-close"}, "count": 30}'
curl -X POST http://localhost:8000/campus/runs -H 'Content-Type: application/json' \
  -d '{"decision": {"title": "Close the dining hall on Sundays"}}'
```

Each week, students hear about the decision first-hand, from peers or from the student
paper. Their six indicators move according to how hard the decision presses on their
circumstances (`services/campus_sim.py`: `PRESET_PROFILES`). Stances follow
bounded-confidence opinion dynamics, and stressed students act: they rally on the
Commons, seek help, take extra shifts or drop a class. The run ends with the equity
report and a decision brief (hardest-hit groups, student objections, mitigations).
Free-text decisions are mapped to a facility and pressure channels by transparent
keyword rules. All pressure values are illustrative.

### `GET /health`

Liveness check.
