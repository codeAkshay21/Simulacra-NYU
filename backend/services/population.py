from collections import Counter
from pathlib import Path
from random import Random
from typing import cast, get_args

from pydantic import BaseModel, Field

from services.names import FIRST_NAMES_F, FIRST_NAMES_M, LAST_NAMES
from models.campus import (
    CampusPreset,
    EquityGroup,
    PopulationPreview,
    School,
    StudentAgent,
    StudentCircumstances,
    UndergradYear,
)


class PopulationProfile(StudentCircumstances):
    weight: int = Field(gt=0)


class PopulationModel(BaseModel):
    campus: CampusPreset
    profiles: list[PopulationProfile] = Field(min_length=1)
    schools: list[School] | None = None


def _load(name: str) -> PopulationModel:
    path = Path(__file__).resolve().parents[1] / "population_models" / f"{name}.json"
    return PopulationModel.model_validate_json(path.read_text(encoding="utf-8"))


NYU_UNDERGRAD = _load("nyu_undergrad")
NYU_TANDON = _load("nyu_tandon")
NYU_ABU_DHABI = _load("nyu_abu_dhabi")
NYU_SHANGHAI = _load("nyu_shanghai")
POPULATION_MODELS = {
    model.campus.id: model for model in (NYU_TANDON, NYU_UNDERGRAD, NYU_ABU_DHABI, NYU_SHANGHAI)
}

_FIRST_NAMES = tuple(dict.fromkeys([*FIRST_NAMES_F, *FIRST_NAMES_M]))
_SCHOOLS = cast(tuple[School, ...], get_args(School))
_YEARS = cast(tuple[UndergradYear, ...], get_args(UndergradYear))


def sample_population(model: PopulationModel, *, seed: int, count: int) -> PopulationPreview:
    rng = Random(seed)
    schools = tuple(model.schools) if model.schools else _SCHOOLS
    profiles = rng.choices(model.profiles, weights=[p.weight for p in model.profiles], k=count)
    names = rng.sample(_FIRST_NAMES, k=count)
    students = [
        StudentAgent.model_validate(
            {
                **profile.model_dump(exclude={"weight"}),
                "id": f"student_{index:02d}",
                "name": f"{first_name} {rng.choice(LAST_NAMES)}",
                "school": rng.choice(schools),
                "year": rng.choice(_YEARS),
            }
        )
        for index, (profile, first_name) in enumerate(zip(profiles, names, strict=True), start=1)
    ]

    counts = Counter(group for student in students for group in student.equity_groups)
    return PopulationPreview(
        campus=model.campus,
        seed=seed,
        students=students,
        group_counts={group: counts[group] for group in EquityGroup},
    )
