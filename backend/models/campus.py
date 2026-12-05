from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, Field


class CampusIndicator(StrEnum):
    FINANCIAL_STRESS = "financial_stress"
    ACADEMIC_RISK = "academic_risk"
    WELLBEING = "wellbeing"
    BELONGING = "belonging"
    TRUST_IN_ADMIN = "trust_in_admin"
    INTENT_TO_LEAVE = "intent_to_leave"


class EquityGroup(StrEnum):
    LOW_INCOME = "low_income"
    FIRST_GEN = "first_gen"
    INTERNATIONAL = "international"
    COMMUTER = "commuter"
    DISABILITY_REGISTERED = "disability_registered"
    WORKING_STUDENT = "working_student"
    CAREGIVER = "caregiver"
    STUDENT_ATHLETE = "student_athlete"
    CAMPUS_RESIDENT = "campus_resident"


IndicatorScore = Annotated[float, Field(ge=0, le=1)]
School = Literal[
    "CAS", "Gallatin", "Silver", "Steinhardt", "Stern", "Tandon", "Tisch", "NYU Abu Dhabi", "NYU Shanghai"
]
UndergradYear = Literal["first_year", "sophomore", "junior", "senior"]
StudentRole = Literal[
    "undergrad_domestic",
    "undergrad_international",
    "first_gen",
    "commuter",
    "working_student",
    "student_parent_caregiver",
    "disability_registered",
    "student_athlete",
]


class CampusIndicators(BaseModel):
    financial_stress: IndicatorScore = 0.5
    academic_risk: IndicatorScore = 0.5
    wellbeing: IndicatorScore = 0.5
    belonging: IndicatorScore = 0.5
    trust_in_admin: IndicatorScore = 0.5
    intent_to_leave: IndicatorScore = 0.5

    def as_scores(self) -> dict[CampusIndicator, float]:
        return {
            CampusIndicator.FINANCIAL_STRESS: self.financial_stress,
            CampusIndicator.ACADEMIC_RISK: self.academic_risk,
            CampusIndicator.WELLBEING: self.wellbeing,
            CampusIndicator.BELONGING: self.belonging,
            CampusIndicator.TRUST_IN_ADMIN: self.trust_in_admin,
            CampusIndicator.INTENT_TO_LEAVE: self.intent_to_leave,
        }


class StudentCircumstances(BaseModel):
    role: StudentRole
    income_band: Literal["low", "middle", "high"]
    aid_status: Literal["full_need", "partial_aid", "merit_only", "none"]
    housing: Literal["nyu_residence", "off_campus_shared", "family_home"]
    first_gen: bool = False
    international: bool = False
    commuter: bool = False
    disability_registered: bool = False
    caregiver: bool = False
    student_athlete: bool = False
    works_hours_per_week: int = Field(default=0, ge=0, le=40)


class StudentAgent(StudentCircumstances):
    id: str
    name: str
    school: School
    year: UndergradYear
    indicators: CampusIndicators = Field(default_factory=CampusIndicators)

    @property
    def equity_groups(self) -> set[EquityGroup]:
        membership = {
            EquityGroup.LOW_INCOME: self.income_band == "low",
            EquityGroup.FIRST_GEN: self.first_gen,
            EquityGroup.INTERNATIONAL: self.international,
            EquityGroup.COMMUTER: self.commuter,
            EquityGroup.DISABILITY_REGISTERED: self.disability_registered,
            EquityGroup.WORKING_STUDENT: self.works_hours_per_week >= 15,
            EquityGroup.CAREGIVER: self.caregiver,
            EquityGroup.STUDENT_ATHLETE: self.student_athlete,
            EquityGroup.CAMPUS_RESIDENT: self.housing == "nyu_residence",
        }
        return {group for group, belongs in membership.items() if belongs}


class CampusPreset(BaseModel):
    id: str
    name: str
    population_model: str
    calibration: Literal["illustrative"]
    population_note: str
    tagline: str = ""


class PopulationPreview(BaseModel):
    campus: CampusPreset
    seed: int
    students: list[StudentAgent]
    group_counts: dict[EquityGroup, int]


class ScenarioPreset(BaseModel):
    id: str
    title: str
    description: str
    objective: str
    groups: tuple[EquityGroup, ...]
    indicators: tuple[CampusIndicator, ...]
    facility_id: str | None = None
    illustrative: Literal[True] = True


IndicatorDelta = dict[CampusIndicator | Literal["cwi"], float]


class GroupImpact(BaseModel):
    group: EquityGroup
    n: int
    status: Literal["evaluated", "insufficient_sample"]
    delta: IndicatorDelta | None = None
    gap: IndicatorDelta | None = None
    flagged_indicators: list[CampusIndicator] = Field(default_factory=list)


class EquityReport(BaseModel):
    campus_delta: IndicatorDelta
    groups: list[GroupImpact]
