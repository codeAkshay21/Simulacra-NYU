from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from models.campus import CampusIndicator as Indicator
from models.campus import CampusPreset, PopulationPreview, ScenarioPreset
from models.campus import EquityGroup as Group
from models.campus_run import FacilityRole
from services.campus_map import MAPS
from services.population import POPULATION_MODELS, sample_population

router = APIRouter(prefix="/presets", tags=["Campus presets"])

DEFAULT_CAMPUS = "nyu_tandon"

# Wording uses {role} placeholders that are filled with each campus's building names.
_TEMPLATES: tuple[tuple[ScenarioPreset, FacilityRole], ...] = (
    (
        ScenarioPreset(
            id="housing-rate-increase",
            title="Raise undergraduate housing rates by 6%",
            description="Increase rates at {residence} and other residence halls by 6% next academic year. Keep the existing housing aid formula.",
            objective="Explore whether students with limited financial flexibility can absorb the increase.",
            groups=(Group.LOW_INCOME, Group.INTERNATIONAL, Group.CAMPUS_RESIDENT),
            indicators=(Indicator.FINANCIAL_STRESS, Indicator.BELONGING, Indicator.INTENT_TO_LEAVE),
        ),
        "residence",
    ),
    (
        ScenarioPreset(
            id="earlier-dining-close",
            title="Close the main dining hall two hours earlier",
            description="Move the {dining} closing time from 10 p.m. to 8 p.m. without adding a late-night meal option.",
            objective="Explore whether students with evening commitments can still access meals.",
            groups=(Group.WORKING_STUDENT, Group.STUDENT_ATHLETE),
            indicators=(Indicator.WELLBEING, Indicator.ACADEMIC_RISK),
        ),
        "dining",
    ),
    (
        ScenarioPreset(
            id="in-person-lectures",
            title="Make large lectures in person only",
            description="Require in-person attendance at large lectures in {lectures} and stop publishing lecture recordings.",
            objective="Explore who faces new barriers to attending class and keeping up with coursework.",
            groups=(Group.COMMUTER, Group.WORKING_STUDENT, Group.DISABILITY_REGISTERED, Group.CAREGIVER),
            indicators=(Indicator.ACADEMIC_RISK, Indicator.BELONGING, Indicator.TRUST_IN_ADMIN),
        ),
        "lectures",
    ),
    (
        ScenarioPreset(
            id="library-overnight-close",
            title="End 24-hour access at {library} during finals",
            description="Close {library} at midnight during finals instead of staying open around the clock.",
            objective="Explore who loses their only workable study time when overnight access ends.",
            groups=(Group.COMMUTER, Group.WORKING_STUDENT, Group.CAREGIVER),
            indicators=(Indicator.ACADEMIC_RISK, Indicator.WELLBEING),
        ),
        "library",
    ),
    (
        ScenarioPreset(
            id="lab-fee",
            title="Charge a $150 materials fee for {labs}",
            description="Introduce a $150 per-semester materials fee for access to {labs}.",
            objective="Explore whether the fee keeps lower-income students out of hands-on project work.",
            groups=(Group.LOW_INCOME, Group.FIRST_GEN),
            indicators=(Indicator.FINANCIAL_STRESS, Indicator.ACADEMIC_RISK, Indicator.BELONGING),
        ),
        "labs",
    ),
    (
        ScenarioPreset(
            id="commuter-lounge",
            title="Open a 24/7 commuter lounge with lockers at {services}",
            description="Convert space at {services} into a round-the-clock commuter lounge with lockers, microwaves and nap pods.",
            objective="Explore whether a dedicated space improves commuters' belonging and wellbeing.",
            groups=(Group.COMMUTER, Group.WORKING_STUDENT),
            indicators=(Indicator.WELLBEING, Indicator.BELONGING),
        ),
        "services",
    ),
)
PRESET_IDS = tuple(template.id for template, _ in _TEMPLATES)


def scenarios_for(campus_id: str) -> tuple[ScenarioPreset, ...]:
    campus_map = MAPS.get(campus_id)
    if campus_map is None:
        raise LookupError(f"Campus '{campus_id}' has no simulation map yet.")
    by_role = campus_map.by_role()
    names = {role: location.name for role, location in by_role.items()}
    return tuple(
        template.model_copy(
            update={
                "title": template.title.format(**names),
                "description": template.description.format(**names),
                "facility_id": by_role[role].id,
            }
        )
        for template, role in _TEMPLATES
    )


def scenario_text(campus_id: str) -> dict[str, tuple[str, str]]:
    return {s.id: (s.title, s.description) for s in scenarios_for(campus_id)}


@router.get("/campuses")
def list_campuses() -> list[CampusPreset]:
    return [model.campus for model in POPULATION_MODELS.values()]


@router.get("/scenarios")
def list_scenarios(campus_id: str = DEFAULT_CAMPUS) -> tuple[ScenarioPreset, ...]:
    try:
        return scenarios_for(campus_id)
    except LookupError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.get("/campuses/{campus_id}/population")
def preview_population(
    campus_id: str,
    seed: Annotated[int, Query(ge=0, le=2**32 - 1)] = 42,
    count: Annotated[int, Query(ge=10, le=50)] = 25,
) -> PopulationPreview:
    model = POPULATION_MODELS.get(campus_id)
    if model is None:
        raise HTTPException(status_code=404, detail="Campus preset not found.")
    return sample_population(model, seed=seed, count=count)
