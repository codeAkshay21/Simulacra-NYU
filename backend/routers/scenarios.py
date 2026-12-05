from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from models.campus import CampusIndicator as Indicator
from models.campus import CampusPreset, PopulationPreview, ScenarioPreset
from models.campus import EquityGroup as Group
from services.population import NYU_UNDERGRAD, sample_population

router = APIRouter(prefix="/presets", tags=["Campus presets"])

_SCENARIOS = (
    ScenarioPreset(
        id="housing-rate-increase",
        title="Raise undergraduate housing rates by 6%",
        description="Increase undergraduate residence hall rates by 6% next academic year. Keep the existing housing aid formula.",
        objective="Explore whether students with limited financial flexibility can absorb the increase.",
        groups=(Group.LOW_INCOME, Group.INTERNATIONAL, Group.CAMPUS_RESIDENT),
        indicators=(Indicator.FINANCIAL_STRESS, Indicator.BELONGING, Indicator.INTENT_TO_LEAVE),
    ),
    ScenarioPreset(
        id="earlier-dining-close",
        title="Close the main dining hall two hours earlier",
        description="Move the main dining hall closing time from 10 p.m. to 8 p.m. without adding a late-night meal option.",
        objective="Explore whether students with evening commitments can still access meals.",
        groups=(Group.WORKING_STUDENT, Group.STUDENT_ATHLETE),
        indicators=(Indicator.WELLBEING, Indicator.ACADEMIC_RISK),
    ),
    ScenarioPreset(
        id="in-person-lectures",
        title="Make large lectures in person only",
        description="Require in-person attendance at large lectures and stop publishing lecture recordings.",
        objective="Explore who faces new barriers to attending class and keeping up with coursework.",
        groups=(Group.COMMUTER, Group.WORKING_STUDENT, Group.DISABILITY_REGISTERED, Group.CAREGIVER),
        indicators=(Indicator.ACADEMIC_RISK, Indicator.BELONGING, Indicator.TRUST_IN_ADMIN),
    ),
)


@router.get("/campuses")
def list_campuses() -> list[CampusPreset]:
    return [NYU_UNDERGRAD.campus]


@router.get("/scenarios")
def list_scenarios() -> tuple[ScenarioPreset, ...]:
    return _SCENARIOS


@router.get("/campuses/{campus_id}/population")
def preview_population(
    campus_id: str,
    seed: Annotated[int, Query(ge=0, le=2**32 - 1)] = 42,
    count: Annotated[int, Query(ge=10, le=50)] = 25,
) -> PopulationPreview:
    if campus_id != NYU_UNDERGRAD.campus.id:
        raise HTTPException(status_code=404, detail="Campus preset not found.")
    return sample_population(NYU_UNDERGRAD, seed=seed, count=count)
