from fastapi import APIRouter, HTTPException

from models.campus_run import CampusMap, CampusRun, CampusRunRequest
from routers.scenarios import scenario_text
from services.campus_map import MAPS
from services.campus_sim import run_campus_simulation

router = APIRouter(prefix="/campus", tags=["Campus simulation"])


@router.get("/maps/{campus_id}")
def get_map(campus_id: str) -> CampusMap:
    campus_map = MAPS.get(campus_id)
    if campus_map is None:
        raise HTTPException(status_code=404, detail="No map for this campus yet.")
    return campus_map


@router.post("/runs")
def create_run(request: CampusRunRequest) -> CampusRun:
    """Play a decision out over a semester on the simulated campus (deterministic per seed)."""
    try:
        return run_campus_simulation(request, scenario_text(request.campus_id))
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
