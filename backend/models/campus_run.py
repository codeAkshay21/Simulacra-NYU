from typing import Literal

from pydantic import BaseModel, Field

from models.campus import (
    CampusIndicator,
    CampusIndicators,
    CampusPreset,
    EquityGroup,
    EquityReport,
    StudentAgent,
)

LocationKind = Literal[
    "residence", "academic", "library", "dining", "makerspace", "services", "green", "transit", "street"
]
# What a place is for in the simulation. Every campus map fills each role exactly once, so
# decisions and student routines work on any campus.
FacilityRole = Literal[
    "residence",
    "lectures",
    "library",
    "labs",
    "commons",
    "dining",
    "services",
    "events",
    "studios",
    "transit",
    "offcampus",
]
FACILITY_ROLES: tuple[FacilityRole, ...] = (
    "residence",
    "lectures",
    "library",
    "labs",
    "commons",
    "dining",
    "services",
    "events",
    "studios",
    "transit",
    "offcampus",
)
Landmark = Literal["fountain", "arch", "highline"]
Phase = Literal["announcement", "adjustment", "settling"]
Mood = Literal["thriving", "content", "uneasy", "stressed", "upset", "furious"]
EventType = Literal[
    "move",
    "chat",
    "protest",
    "seek_help",
    "adjust_finances",
    "academic_change",
    "organise",
    "publish",
    "admin_response",
]


class CampusLocation(BaseModel):
    """A building or open space on the stylised campus map (grid units, origin top-left)."""

    id: str
    name: str
    short: str
    kind: LocationKind
    role: FacilityRole | None = None
    landmark: Landmark | None = None
    x: int
    y: int
    w: int
    h: int
    blurb: str


class Road(BaseModel):
    name: str
    x: int
    y: int
    w: int
    h: int


class CampusMap(BaseModel):
    campus_id: str
    width: int
    height: int
    locations: list[CampusLocation]
    roads: list[Road]
    note: str
    theme: Literal["city", "desert"] = "city"

    def by_role(self) -> dict[FacilityRole, "CampusLocation"]:
        return {location.role: location for location in self.locations if location.role}


class DecisionProfile(BaseModel):
    """How a decision presses on students: a base push plus extra push for specific groups.

    Values are per-indicator shifts at full exposure; positive raises the score, so a positive
    financial_stress value is harmful while a positive wellbeing value is helpful.
    """

    facility_id: str
    base: dict[CampusIndicator, float]
    group_pressure: dict[EquityGroup, dict[CampusIndicator, float]] = Field(default_factory=dict)
    controversy: float = Field(ge=0, le=1)
    channels: list[str] = Field(default_factory=list)


class DecisionInput(BaseModel):
    preset_id: str | None = None
    title: str | None = Field(default=None, max_length=160)
    description: str | None = Field(default=None, max_length=2000)
    facility_id: str | None = None


class CampusRunRequest(BaseModel):
    campus_id: str = "nyu_tandon"
    decision: DecisionInput
    seed: int = Field(default=42, ge=0, le=2**32 - 1)
    count: int = Field(default=30, ge=10, le=50)
    weeks: int = Field(default=12, ge=4, le=16)


class ResolvedDecision(BaseModel):
    preset_id: str | None
    title: str
    description: str
    facility_id: str
    profile: DecisionProfile
    source: Literal["preset", "keywords"]


class CampusEvent(BaseModel):
    type: EventType
    student_id: str | None
    location_id: str
    text: str
    target_id: str | None = None


class StudentState(BaseModel):
    indicators: CampusIndicators
    stance: float = Field(ge=-1, le=1)
    mood: Mood
    aware: bool
    location_id: str


class CampusSnapshot(BaseModel):
    indicators: CampusIndicators
    cwi: float
    stance: float
    aware: int
    protesting: int


class CampusWeek(BaseModel):
    week: int
    phase: Phase
    headline: str
    events: list[CampusEvent]
    students: dict[str, StudentState]
    campus: CampusSnapshot


class DecisionBrief(BaseModel):
    headline: str
    cwi_change: float
    support_share: float
    oppose_share: float
    most_affected: list[EquityGroup]
    most_helped: list[EquityGroup]
    objections: list[str]
    mitigations: list[str]
    caveat: str


class CampusRun(BaseModel):
    campus: CampusPreset
    map: CampusMap
    decision: ResolvedDecision
    seed: int
    students: list[StudentAgent]
    homes: dict[str, str]
    baseline: CampusSnapshot
    weeks: list[CampusWeek]
    report: EquityReport
    brief: DecisionBrief
