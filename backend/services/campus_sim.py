"""Deterministic semester simulation for a campus decision.

A seeded, rule-based engine (no LLM needed) that plays a decision out week by week:
information spreads through conversations, each student's indicators move with how hard the
decision presses on their circumstances, stances shift by bounded-confidence opinion
dynamics, and stressed students act (protest, seek help, take extra shifts, drop classes).
The output is replayable on the campus map and ends in an equity report and decision brief.
Everything is illustrative: fictional students and hand-set pressure values.
"""

import re
from collections import Counter
from math import ceil, tanh
from typing import cast, final
from random import Random
from statistics import fmean

from models.campus import (
    CampusIndicator as I,
)
from models.campus import (
    CampusIndicators,
    EquityGroup,
    EquityReport,
    StudentAgent,
)
from models.campus import EquityGroup as G
from models.campus_run import (
    CampusEvent,
    FacilityRole,
    CampusMap,
    CampusRun,
    CampusRunRequest,
    CampusSnapshot,
    CampusWeek,
    DecisionBrief,
    DecisionInput,
    DecisionProfile,
    Mood,
    Phase,
    ResolvedDecision,
    StudentState,
)
from services.campus_map import MAPS
from services.equity import build_equity_report, campus_wellbeing_index
from services.population import POPULATION_MODELS, sample_population

# ── Decision catalogue ────────────────────────────────────────────────

PRESET_PROFILES: dict[str, DecisionProfile] = {
    "housing-rate-increase": DecisionProfile(
        facility_id="residence",
        base={I.FINANCIAL_STRESS: 0.08, I.TRUST_IN_ADMIN: -0.05, I.BELONGING: -0.02},
        group_pressure={
            G.LOW_INCOME: {I.FINANCIAL_STRESS: 0.18, I.INTENT_TO_LEAVE: 0.12, I.BELONGING: -0.06},
            G.INTERNATIONAL: {I.FINANCIAL_STRESS: 0.12, I.INTENT_TO_LEAVE: 0.06},
            G.CAMPUS_RESIDENT: {I.FINANCIAL_STRESS: 0.10, I.TRUST_IN_ADMIN: -0.06},
        },
        controversy=0.7,
        channels=["cost", "housing"],
    ),
    "earlier-dining-close": DecisionProfile(
        facility_id="dining",
        base={I.WELLBEING: -0.04},
        group_pressure={
            G.WORKING_STUDENT: {I.WELLBEING: -0.16, I.ACADEMIC_RISK: 0.10, I.FINANCIAL_STRESS: 0.06},
            G.STUDENT_ATHLETE: {I.WELLBEING: -0.14, I.ACADEMIC_RISK: 0.06},
            G.COMMUTER: {I.WELLBEING: -0.06},
        },
        controversy=0.45,
        channels=["access", "schedule"],
    ),
    "in-person-lectures": DecisionProfile(
        facility_id="lectures",
        base={I.TRUST_IN_ADMIN: -0.04, I.BELONGING: 0.03},
        group_pressure={
            G.COMMUTER: {I.ACADEMIC_RISK: 0.14, I.WELLBEING: -0.06},
            G.WORKING_STUDENT: {I.ACADEMIC_RISK: 0.16, I.FINANCIAL_STRESS: 0.04},
            G.DISABILITY_REGISTERED: {
                I.ACADEMIC_RISK: 0.18,
                I.BELONGING: -0.10,
                I.TRUST_IN_ADMIN: -0.08,
            },
            G.CAREGIVER: {I.ACADEMIC_RISK: 0.18, I.INTENT_TO_LEAVE: 0.10},
        },
        controversy=0.6,
        channels=["attendance"],
    ),
    "library-overnight-close": DecisionProfile(
        facility_id="library",
        base={I.ACADEMIC_RISK: 0.04, I.WELLBEING: -0.04},
        group_pressure={
            G.COMMUTER: {I.ACADEMIC_RISK: 0.12, I.WELLBEING: -0.06},
            G.WORKING_STUDENT: {I.ACADEMIC_RISK: 0.14, I.WELLBEING: -0.08},
            G.CAREGIVER: {I.ACADEMIC_RISK: 0.10},
            G.INTERNATIONAL: {I.ACADEMIC_RISK: 0.05, I.BELONGING: -0.04},
        },
        controversy=0.5,
        channels=["access", "study_space"],
    ),
    "lab-fee": DecisionProfile(
        facility_id="labs",
        base={I.FINANCIAL_STRESS: 0.04, I.TRUST_IN_ADMIN: -0.03},
        group_pressure={
            G.LOW_INCOME: {I.FINANCIAL_STRESS: 0.14, I.ACADEMIC_RISK: 0.08, I.BELONGING: -0.06},
            G.FIRST_GEN: {I.FINANCIAL_STRESS: 0.08, I.BELONGING: -0.06},
            G.INTERNATIONAL: {I.FINANCIAL_STRESS: 0.05},
        },
        controversy=0.4,
        channels=["cost"],
    ),
    "commuter-lounge": DecisionProfile(
        facility_id="services",
        base={I.BELONGING: 0.04, I.TRUST_IN_ADMIN: 0.04},
        group_pressure={
            G.COMMUTER: {I.WELLBEING: 0.12, I.BELONGING: 0.12, I.ACADEMIC_RISK: -0.06},
            G.WORKING_STUDENT: {I.WELLBEING: 0.06, I.ACADEMIC_RISK: -0.04},
            G.CAREGIVER: {I.WELLBEING: 0.06},
        },
        controversy=0.15,
        channels=["access", "belonging"],
    ),
}

# Keyword rules for free-text decisions: (pattern, facility role, channel).
_FACILITY_RULES: tuple[tuple[str, FacilityRole, str], ...] = (
    (r"hous|dorm|residen|rent|room", "residence", "housing"),
    (r"dining|meal|food|cafe|caf\u00e9|kitchen", "dining", "access"),
    (r"librar|study space|study room|quiet", "library", "access"),
    (r"maker|lab\b|labs\b|workshop|3d print|equipment", "labs", "cost"),
    (r"lecture|class|attendance|record|course|exam|grading", "lectures", "attendance"),
    (r"counsel|wellness|mental|health|therap", "services", "wellness"),
    (r"advis|financial aid|global services|visa|ogs", "services", "wellness"),
    (r"club|event|student government", "events", "belonging"),
    (r"commut|subway|metro|shuttle|bus\b|transit|train|metrocard", "transit", "commute"),
    (r"studio|media|theat|rehears", "studios", "access"),
)
_KIND_CHANNEL = {
    "residence": "housing",
    "library": "access",
    "dining": "access",
    "makerspace": "cost",
    "services": "wellness",
    "transit": "commute",
    "academic": "attendance",
    "green": "belonging",
}
_COST = re.compile(r"\$|fee|tuition|price|cost|charge|rate|fine")
_HELPFUL = re.compile(
    r"\b(extend|expand|add|adds|open|opens|free|waive|lower|reduce (the )?(fee|cost|price|rate)|"
    + r"cut (the )?(fee|cost|price)|hire|more|increase (hours|staff|aid|access)|subsidi[sz]e|restore)"
)
_HARMFUL = re.compile(
    r"\b(raise|raises|increase|cut|cuts|close|closes|closing|earlier|reduce|remove|end|ends|"
    + r"eliminate|require|requires|mandatory|ban|limit|restrict|stop|charge)"
)

_CHANNEL_PROFILES: dict[str, tuple[dict[I, float], dict[G, dict[I, float]]]] = {
    "cost": (
        {I.FINANCIAL_STRESS: 0.06, I.TRUST_IN_ADMIN: -0.03},
        {
            G.LOW_INCOME: {I.FINANCIAL_STRESS: 0.14, I.INTENT_TO_LEAVE: 0.08},
            G.FIRST_GEN: {I.FINANCIAL_STRESS: 0.08},
            G.INTERNATIONAL: {I.FINANCIAL_STRESS: 0.08},
        },
    ),
    "housing": (
        {I.FINANCIAL_STRESS: 0.04, I.BELONGING: -0.02},
        {
            G.CAMPUS_RESIDENT: {I.FINANCIAL_STRESS: 0.08, I.BELONGING: -0.06},
            G.INTERNATIONAL: {I.BELONGING: -0.06, I.INTENT_TO_LEAVE: 0.06},
        },
    ),
    "access": (
        {I.WELLBEING: -0.04, I.ACADEMIC_RISK: 0.03},
        {
            G.WORKING_STUDENT: {I.ACADEMIC_RISK: 0.10, I.WELLBEING: -0.08},
            G.COMMUTER: {I.ACADEMIC_RISK: 0.08, I.WELLBEING: -0.06},
            G.CAREGIVER: {I.ACADEMIC_RISK: 0.08},
            G.STUDENT_ATHLETE: {I.WELLBEING: -0.06},
        },
    ),
    "attendance": (
        {I.TRUST_IN_ADMIN: -0.04},
        {
            G.COMMUTER: {I.ACADEMIC_RISK: 0.12},
            G.WORKING_STUDENT: {I.ACADEMIC_RISK: 0.12},
            G.DISABILITY_REGISTERED: {I.ACADEMIC_RISK: 0.16, I.BELONGING: -0.08},
            G.CAREGIVER: {I.ACADEMIC_RISK: 0.14, I.INTENT_TO_LEAVE: 0.06},
        },
    ),
    "wellness": (
        {I.WELLBEING: -0.06, I.TRUST_IN_ADMIN: -0.03},
        {
            G.DISABILITY_REGISTERED: {I.WELLBEING: -0.14, I.ACADEMIC_RISK: 0.08},
            G.INTERNATIONAL: {I.WELLBEING: -0.06, I.BELONGING: -0.06},
            G.LOW_INCOME: {I.WELLBEING: -0.06},
        },
    ),
    "belonging": (
        {I.BELONGING: -0.06},
        {G.FIRST_GEN: {I.BELONGING: -0.08}, G.INTERNATIONAL: {I.BELONGING: -0.08}},
    ),
    "commute": (
        {I.WELLBEING: -0.02},
        {
            G.COMMUTER: {I.ACADEMIC_RISK: 0.10, I.WELLBEING: -0.10},
            G.CAREGIVER: {I.WELLBEING: -0.06},
        },
    ),
}


def _merge(target: dict[I, float], extra: dict[I, float], sign: float = 1.0) -> None:
    for indicator, value in extra.items():
        target[indicator] = target.get(indicator, 0.0) + sign * value


def classify_decision(
    title: str, description: str, facility_id: str | None, campus_map: CampusMap
) -> DecisionProfile:
    """Turn a free-text decision into a pressure profile with transparent keyword rules."""
    text = f"{title} {description}".lower()
    roles = campus_map.by_role()
    channels: list[str] = []
    facility = facility_id
    # A building named in the text wins (e.g. "Bobst", "Othmer", "Highline").
    for location in campus_map.locations:
        names = {location.short.lower(), location.name.lower(), location.name.split()[0].lower()}
        if any(len(n) > 3 and re.search(rf"\b{re.escape(n)}\b", text) for n in names):
            facility = facility or location.id
            channel = _KIND_CHANNEL.get(location.kind)
            if channel and channel not in channels:
                channels.append(channel)
            break
    for pattern, role, channel in _FACILITY_RULES:
        if re.search(pattern, text):
            facility = facility or roles[role].id
            if channel not in channels:
                channels.append(channel)
    if _COST.search(text) and "cost" not in channels:
        channels.insert(0, "cost")
    if not channels:
        channels = ["access"]
    facility = facility or roles["commons"].id

    helpful = len(_HELPFUL.findall(text))
    harmful = len(_HARMFUL.findall(text))
    sign = -1.0 if helpful > harmful else 1.0

    base: dict[I, float] = {}
    groups: dict[G, dict[I, float]] = {}
    for channel in channels[:3]:
        channel_base, channel_groups = _CHANNEL_PROFILES[channel]
        _merge(base, channel_base, sign)
        for group, pressure in channel_groups.items():
            _merge(groups.setdefault(group, {}), pressure, sign)
    controversy = 0.2 if sign < 0 else min(0.8, 0.35 + 0.1 * len(channels) + 0.05 * harmful)
    return DecisionProfile(
        facility_id=facility,
        base=base,
        group_pressure=groups,
        controversy=round(controversy, 2),
        channels=channels,
    )


def resolve_decision(
    decision: DecisionInput, presets: dict[str, tuple[str, str]], campus_map: CampusMap
) -> ResolvedDecision:
    location_ids = {location.id for location in campus_map.locations}
    if decision.facility_id is not None and decision.facility_id not in location_ids:
        raise ValueError(f"Unknown facility '{decision.facility_id}'.")
    if decision.preset_id:
        if decision.preset_id not in PRESET_PROFILES or decision.preset_id not in presets:
            raise LookupError(f"Unknown decision preset '{decision.preset_id}'.")
        title, description = presets[decision.preset_id]
        profile = PRESET_PROFILES[decision.preset_id]
        role = cast(FacilityRole, profile.facility_id)  # preset profiles name a facility role
        facility = decision.facility_id or campus_map.by_role()[role].id
        profile = profile.model_copy(update={"facility_id": facility})
        return ResolvedDecision(
            preset_id=decision.preset_id,
            title=title,
            description=description,
            facility_id=profile.facility_id,
            profile=profile,
            source="preset",
        )
    title = (decision.title or "").strip()
    description = (decision.description or "").strip()
    if not title and not description:
        raise ValueError("Describe the decision or choose a preset.")
    profile = classify_decision(title, description, decision.facility_id, campus_map)
    return ResolvedDecision(
        preset_id=None,
        title=title or description[:80],
        description=description or title,
        facility_id=profile.facility_id,
        profile=profile,
        source="keywords",
    )


# ── Student dynamics ──────────────────────────────────────────────────

_GROUP_LABEL = {
    G.LOW_INCOME: "low-income",
    G.FIRST_GEN: "first-generation",
    G.INTERNATIONAL: "international",
    G.COMMUTER: "commuter",
    G.DISABILITY_REGISTERED: "disability-registered",
    G.WORKING_STUDENT: "working",
    G.CAREGIVER: "caregiving",
    G.STUDENT_ATHLETE: "student-athlete",
    G.CAMPUS_RESIDENT: "campus-resident",
}
_HIGHER_IS_WORSE = {I.FINANCIAL_STRESS, I.ACADEMIC_RISK, I.INTENT_TO_LEAVE}
_OPPOSE_LINES = {
    I.FINANCIAL_STRESS: (
        "As a {group} student, the {place} change is money I don't have.",
        "If this goes through I'm picking up another shift just to cover it.",
        "My aid package doesn't stretch to cover the {place} change.",
    ),
    I.ACADEMIC_RISK: (
        "With the {place} change I honestly don't know how I'll keep up with problem sets.",
        "The {place} change hits {group} students' grades first.",
        "I'm already behind; the {place} change makes it worse.",
    ),
    I.WELLBEING: (
        "The {place} change means skipping meals or sleep on my long days.",
        "I'm running on empty since they announced the {place} change.",
        "Nobody asked {group} students how the {place} change would land.",
    ),
    I.BELONGING: (
        "Feels like the {place} change was designed for someone who isn't me.",
        "The {place} change makes campus feel less like it's for {group} students.",
    ),
    I.TRUST_IN_ADMIN: (
        "Did anyone in admin actually ask students before the {place} change?",
        "Read the email twice; still no reason given for the {place} change.",
    ),
    I.INTENT_TO_LEAVE: (
        "I've started looking at transfer options because of the {place} change.",
        "If the {place} change sticks I might take a semester off.",
    ),
}
_SUPPORT_LINES = (
    "Honestly the {place} change makes things easier for me.",
    "Finally a change at {place} that thinks about {group} students.",
    "The {place} change seems fair if they explain it properly.",
)
_NEUTRAL_LINES = (
    "Did you see the email about {place}? Not sure what to make of it yet.",
    "I don't think the {place} change affects me much, but my roommate is worried.",
    "Waiting to see how the {place} change plays out.",
)
_ROUTINE: dict[str, str] = {
    "lectures": "heads to a lecture in {short}",
    "library": "studies at {short}",
    "labs": "works on a project at {short}",
    "dining": "grabs a meal",
    "commons": "hangs out at {short}",
    "studios": "has a studio session at {short}",
    "events": "goes to a club meeting at {short}",
    "services": "stops by student services",
    "residence": "heads back to {short}",
    "offcampus": "heads home",
    "transit": "catches the train",
    "": "has class at {short}",
}
_MITIGATION = {
    I.FINANCIAL_STRESS: "Offset the cost for {group} students with targeted aid or a fee waiver before rollout.",
    I.ACADEMIC_RISK: "Keep a flexible option (recordings, extended hours or an alternative space) for {group} students.",
    I.WELLBEING: "Provide a workable alternative for {group} students so the change doesn't cost them meals or sleep.",
    I.BELONGING: "Hold a listening session with {group} students and adjust the plan before it is final.",
    I.TRUST_IN_ADMIN: "Publish the rationale, the data behind it and a review date alongside the announcement.",
    I.INTENT_TO_LEAVE: "Have advisors reach out proactively to {group} students who report considering leave.",
}
_RESIDENCE_HOME: dict[str, FacilityRole] = {
    "nyu_residence": "residence",
    "off_campus_shared": "offcampus",
    "family_home": "transit",
}


def _clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def _baseline(student: StudentAgent, rng: Random) -> CampusIndicators:
    groups = student.equity_groups
    jitter = lambda: rng.uniform(-0.04, 0.04)  # noqa: E731
    return CampusIndicators(
        financial_stress=_clamp(
            0.35 + 0.18 * (student.income_band == "low") - 0.1 * (student.income_band == "high") + jitter()
        ),
        academic_risk=_clamp(
            0.3 + 0.1 * (G.WORKING_STUDENT in groups) + 0.06 * (G.CAREGIVER in groups) + jitter()
        ),
        wellbeing=_clamp(0.62 - 0.06 * (G.WORKING_STUDENT in groups) - 0.04 * (G.COMMUTER in groups) + jitter()),
        belonging=_clamp(0.6 - 0.07 * (G.FIRST_GEN in groups) - 0.06 * (G.COMMUTER in groups) + jitter()),
        trust_in_admin=_clamp(0.55 + jitter()),
        intent_to_leave=_clamp(0.15 + 0.05 * (student.income_band == "low") + jitter()),
    )


def _pressure(student: StudentAgent, profile: DecisionProfile) -> dict[I, float]:
    total = dict(profile.base)
    for group in student.equity_groups:
        _merge(total, profile.group_pressure.get(group, {}))
    return total


def _harm(pressure: dict[I, float]) -> float:
    neutral = CampusIndicators()
    shifted = CampusIndicators(
        **{
            indicator.value: _clamp(score + pressure.get(indicator, 0.0))
            for indicator, score in neutral.as_scores().items()
        }
    )
    return campus_wellbeing_index(neutral) - campus_wellbeing_index(shifted)


def _top_harm(pressure: dict[I, float]) -> I:
    def harm(indicator: I) -> float:
        value = pressure.get(indicator, 0.0)
        return value if indicator in _HIGHER_IS_WORSE else -value

    return max(I, key=harm)


def _realised(weeks_aware: int, total_weeks: int) -> float:
    """Share of the full pressure a student feels after being aware for N weeks."""
    if weeks_aware <= 0:
        return 0.0
    ramp = min(1.0, weeks_aware / max(2.0, total_weeks * 0.45))
    return ramp


_MOOD_LADDER: tuple[tuple[float, Mood], ...] = (
    (0.62, "thriving"),
    (0.56, "content"),
    (0.5, "uneasy"),
    (0.45, "stressed"),
    (0.4, "upset"),
)


def _mood(cwi: float) -> Mood:
    for threshold, mood in _MOOD_LADDER:
        if cwi >= threshold:
            return mood
    return "furious"


def _phase(week: int, total: int) -> Phase:
    if week <= max(2, round(total * 0.25)):
        return "announcement"
    if week <= round(total * 0.75):
        return "adjustment"
    return "settling"


def _snapshot(states: dict[str, StudentState], protesting: int) -> CampusSnapshot:
    rows = [state.indicators.as_scores() for state in states.values()]
    mean = CampusIndicators(**{indicator.value: fmean(row[indicator] for row in rows) for indicator in I})
    return CampusSnapshot(
        indicators=mean,
        cwi=campus_wellbeing_index(mean),
        stance=fmean(state.stance for state in states.values()),
        aware=sum(state.aware for state in states.values()),
        protesting=protesting,
    )


@final
class _Student:
    def __init__(
        self, agent: StudentAgent, profile: DecisionProfile, rng: Random, home: str, campus: str
    ) -> None:
        self.agent = agent
        self.pressure = _pressure(agent, profile)
        self.sensitivity = rng.uniform(0.8, 1.2)
        self.harm = _harm(self.pressure) * self.sensitivity
        self.personal_stance = _clamp(-self.harm * 10 + rng.gauss(0, 0.2), -1.0, 1.0)
        self.stance = rng.uniform(-0.1, 0.1)
        self.aware_since: int | None = None
        self.coping: dict[I, float] = {}
        self.cooldown: Counter[str] = Counter()
        self.home = home
        self.top_harm = _top_harm(self.pressure)
        self.label = next(
            (_GROUP_LABEL[g] for g in profile.group_pressure if g in agent.equity_groups),
            next((_GROUP_LABEL[g] for g in sorted(agent.equity_groups)), campus),
        )

    def indicators(self, baseline: CampusIndicators, week: int, total: int) -> CampusIndicators:
        realised = 0.0 if self.aware_since is None else _realised(week - self.aware_since + 1, total)
        scores = baseline.as_scores()
        return CampusIndicators(
            **{
                indicator.value: _clamp(
                    score
                    + self.pressure.get(indicator, 0.0) * realised * self.sensitivity
                    + max(-0.06, min(0.06, self.coping.get(indicator, 0.0)))
                    + (0.08 * self.stance if indicator is I.TRUST_IN_ADMIN else 0.0)
                )
                for indicator, score in scores.items()
            }
        )


def _line(student: _Student, place: str, rng: Random) -> str:
    if student.stance <= -0.2:
        options = _OPPOSE_LINES[student.top_harm]
    elif student.stance >= 0.2:
        options = _SUPPORT_LINES
    else:
        options = _NEUTRAL_LINES
    return rng.choice(options).format(place=place, group=student.label)


def run_campus_simulation(request: CampusRunRequest, presets: dict[str, tuple[str, str]]) -> CampusRun:
    population = POPULATION_MODELS.get(request.campus_id)
    campus_map = MAPS.get(request.campus_id)
    if population is None or campus_map is None:
        raise LookupError(f"Campus '{request.campus_id}' has no simulation map yet.")

    decision = resolve_decision(request.decision, presets, campus_map)
    profile = decision.profile
    rng = Random(request.seed * 7919 + 17)
    preview = sample_population(population, seed=request.seed, count=request.count)
    roster = [s.model_copy(update={"indicators": _baseline(s, rng)}) for s in preview.students]
    roles = campus_map.by_role()
    loc = {role: location.id for role, location in roles.items()}
    commons = roles["commons"]
    campus_label = population.campus.name.split(" ")[0]
    sims = {
        s.id: _Student(s, profile, rng, loc[_RESIDENCE_HOME[s.housing]], campus_label) for s in roster
    }
    role_of = {location.id: location.role or "" for location in campus_map.locations}
    short_of = {location.id: location.short for location in campus_map.locations}
    extra_classrooms = [x.id for x in campus_map.locations if x.role is None and x.kind == "academic"]
    baselines = {s.id: s.indicators for s in roster}
    place = next(loc.short for loc in campus_map.locations if loc.id == profile.facility_id)
    total = request.weeks

    initial = {
        sid: StudentState(
            indicators=baselines[sid], stance=0.0, mood=_mood(campus_wellbeing_index(baselines[sid])),
            aware=False, location_id=sim.home,
        )
        for sid, sim in sims.items()
    }
    baseline_snapshot = _snapshot(initial, 0)

    # Directly affected students hear first; everyone else learns through peers and the paper.
    for sim in sims.values():
        directly = any(group in profile.group_pressure for group in sim.agent.equity_groups)
        if rng.random() < (0.75 if directly else 0.25):
            sim.aware_since = 1

    weeks: list[CampusWeek] = []
    admin_responded = False
    published = False
    for week in range(1, total + 1):
        phase = _phase(week, total)
        events: list[CampusEvent] = []
        locations: dict[str, str] = {}
        protesters: list[str] = []

        if not published and week >= 2 and profile.controversy >= 0.4:
            published = True
            events.append(
                CampusEvent(
                    type="publish", student_id=None, location_id=commons.id,
                    text=f"Student paper runs the story: “{decision.title}”. Word spreads across campus.",
                )
            )
            for sim in sims.values():
                if sim.aware_since is None and rng.random() < 0.55:
                    sim.aware_since = week

        # Stance: pull toward personal stake, then controversy amplification.
        for sim in sims.values():
            if sim.aware_since is None:
                continue
            sim.stance += 0.35 * (sim.personal_stance - sim.stance)
            sim.stance += 0.03 * profile.controversy * tanh(3 * sim.stance)
            sim.stance = _clamp(sim.stance, -1.0, 1.0)

        current = {sid: sim.indicators(baselines[sid], week, total) for sid, sim in sims.items()}

        # Actions and movement.
        for sid in sorted(sims):
            sim = sims[sid]
            ind = current[sid]
            name = sim.agent.name.split()[0]
            aware = sim.aware_since is not None
            for key in list(sim.cooldown):
                sim.cooldown[key] = max(0, sim.cooldown[key] - 1)
            if aware and sim.stance < -0.55 and profile.controversy >= 0.4 and week >= 2 and rng.random() < 0.6:
                locations[sid] = commons.id
                protesters.append(sid)
                continue
            if aware and ind.wellbeing < 0.5 and not sim.cooldown["help"]:
                sim.cooldown["help"] = 3
                sim.coping[I.WELLBEING] = sim.coping.get(I.WELLBEING, 0.0) + 0.04
                locations[sid] = loc["services"]
                events.append(CampusEvent(type="seek_help", student_id=sid, location_id=loc["services"],
                                          text=f"{name} books a session with the wellness counsellor."))
                continue
            if aware and ind.financial_stress > 0.62 and not sim.cooldown["money"]:
                sim.cooldown["money"] = 4
                sim.coping[I.FINANCIAL_STRESS] = sim.coping.get(I.FINANCIAL_STRESS, 0.0) - 0.015
                sim.coping[I.ACADEMIC_RISK] = sim.coping.get(I.ACADEMIC_RISK, 0.0) + 0.03
                locations[sid] = loc["transit"]
                events.append(CampusEvent(type="adjust_finances", student_id=sid, location_id=loc["transit"],
                                          text=f"{name} picks up extra shifts off campus to cover the gap."))
                continue
            if aware and ind.academic_risk > 0.5 and not sim.cooldown["academic"]:
                sim.cooldown["academic"] = 99
                sim.coping[I.ACADEMIC_RISK] = sim.coping.get(I.ACADEMIC_RISK, 0.0) - 0.04
                sim.coping[I.INTENT_TO_LEAVE] = sim.coping.get(I.INTENT_TO_LEAVE, 0.0) + 0.03
                locations[sid] = loc["services"]
                events.append(CampusEvent(type="academic_change", student_id=sid, location_id=loc["services"],
                                          text=f"{name} meets an advisor and drops to a lighter course load."))
                continue
            options = [
                loc["lectures"], loc["library"], loc["labs"], loc["dining"], commons.id,
                loc["studios"], loc["events"], sim.home, *extra_classrooms,
            ]
            weights = [3, 3, 2, 2, 2, 1, 1, 2, *([2] * len(extra_classrooms))]
            if aware and profile.facility_id in options:
                weights[options.index(profile.facility_id)] += 3
            locations[sid] = rng.choices(options, weights=weights)[0]

        if len(protesters) >= 3:
            events.append(
                CampusEvent(type="protest", student_id=protesters[0], location_id=commons.id,
                            text=f"{len(protesters)} students rally at {commons.name} against the {place} change.")
            )
            if week >= 3 and not any(e.type == "organise" for w in weeks for e in w.events):
                events.append(
                    CampusEvent(type="organise", student_id=protesters[-1], location_id=loc["events"],
                                text="Student government starts a petition and asks admin for a town hall.")
                )
        else:
            for sid in protesters:
                locations[sid] = loc["events"]
                events.append(CampusEvent(type="organise", student_id=sid, location_id=loc["events"],
                                          text=f"{sims[sid].agent.name.split()[0]} starts a group chat about the {place} change."))

        # Conversations: peers in the same place talk; awareness and stances spread.
        by_place: dict[str, list[str]] = {}
        for sid, place_id in locations.items():
            by_place.setdefault(place_id, []).append(sid)
        for place_id, present in sorted(by_place.items()):
            rng.shuffle(present)
            for a, b in zip(present[::2], present[1::2], strict=False):
                sa, sb = sims[a], sims[b]
                if sa.aware_since is None and sb.aware_since is None:
                    continue
                for listener in (sa, sb):
                    if listener.aware_since is None:
                        listener.aware_since = week
                if abs(sa.stance - sb.stance) < 0.7:
                    mid = (sa.stance + sb.stance) / 2
                    sa.stance += 0.25 * (mid - sa.stance)
                    sb.stance += 0.25 * (mid - sb.stance)
                speaker = sa if abs(sa.stance) >= abs(sb.stance) else sb
                if rng.random() < 0.6:
                    events.append(
                        CampusEvent(type="chat", student_id=speaker.agent.id, location_id=place_id,
                                    target_id=(sb if speaker is sa else sa).agent.id,
                                    text=_line(speaker, place, rng))
                    )

        # Admin responds once opposition is visible.
        mean_stance = fmean(sim.stance for sim in sims.values())
        if not admin_responded and week >= ceil(total / 2) and mean_stance < -0.2:
            admin_responded = True
            events.append(
                CampusEvent(type="admin_response", student_id=None, location_id=loc["services"],
                            text="Administration hosts a listening session and promises to review the plan.")
            )
            for sim in sims.values():
                sim.coping[I.TRUST_IN_ADMIN] = sim.coping.get(I.TRUST_IN_ADMIN, 0.0) + 0.03

        for sid, place_id in locations.items():
            sim = sims[sid]
            if not any(e.student_id == sid for e in events) and rng.random() < 0.25:
                routine = _ROUTINE[role_of[place_id]].format(short=short_of[place_id])
                events.append(CampusEvent(type="move", student_id=sid, location_id=place_id,
                                          text=f"{sim.agent.name.split()[0]} {routine}."))

        current = {sid: sim.indicators(baselines[sid], week, total) for sid, sim in sims.items()}
        states = {
            sid: StudentState(
                indicators=current[sid],
                stance=round(sim.stance, 4),
                mood=_mood(campus_wellbeing_index(current[sid])),
                aware=sim.aware_since is not None,
                location_id=locations[sid],
            )
            for sid, sim in sims.items()
        }
        snapshot = _snapshot(states, len(protesters))
        weeks.append(
            CampusWeek(
                week=week, phase=phase, headline=_headline(week, phase, events, snapshot, len(sims)),
                events=events, students=states, campus=snapshot,
            )
        )

    final = {sid: weeks[-1].students[sid].indicators for sid in sims}
    report = build_equity_report(roster, final)
    brief = _brief(decision, report, weeks, sims, baseline_snapshot, place)
    return CampusRun(
        campus=population.campus, map=campus_map, decision=decision, seed=request.seed,
        students=roster, homes={sid: sim.home for sid, sim in sims.items()},
        baseline=baseline_snapshot, weeks=weeks, report=report, brief=brief,
    )


def _headline(week: int, phase: Phase, events: list[CampusEvent], snap: CampusSnapshot, n: int) -> str:
    for kind in ("admin_response", "protest", "publish", "organise"):
        found = next((e for e in events if e.type == kind), None)
        if found:
            return found.text
    if phase == "announcement":
        return f"Week {week}: {snap.aware}/{n} students have heard about the decision."
    if phase == "adjustment":
        return f"Week {week}: students adjust their routines; campus mood is {_mood(snap.cwi)}."
    return f"Week {week}: things settle; campus wellbeing index at {snap.cwi:.2f}."


def _brief(
    decision: ResolvedDecision,
    report: EquityReport,
    weeks: list[CampusWeek],
    sims: dict[str, _Student],
    baseline: CampusSnapshot,
    place: str,
) -> DecisionBrief:
    final = weeks[-1]
    stances = [state.stance for state in final.students.values()]
    support = sum(s > 0.2 for s in stances) / len(stances)
    oppose = sum(s < -0.2 for s in stances) / len(stances)
    cwi_change = final.campus.cwi - baseline.cwi

    evaluated = [g for g in report.groups if g.status == "evaluated" and g.gap is not None]
    # Flagged groups (gap past the equity threshold) first, then groups clearly below average.
    flagged = sorted(
        (
            g
            for g in evaluated
            if g.flagged_indicators
            or (g.gap and g.delta and g.gap["cwi"] < -0.015 and g.delta["cwi"] < 0)  # type: ignore[index]
        ),
        key=lambda g: (not g.flagged_indicators, g.gap["cwi"] if g.gap else 0.0),  # type: ignore[index]
    )
    most_affected: list[EquityGroup] = [g.group for g in flagged][:4]
    helped = sorted(
        (g for g in evaluated if g.delta and g.delta["cwi"] > 0.01),  # type: ignore[index]
        key=lambda g: -(g.delta["cwi"] if g.delta else 0.0),  # type: ignore[index]
    )
    most_helped: list[EquityGroup] = [g.group for g in helped][:3]

    opposed = sorted(sims.values(), key=lambda s: s.stance)
    objections: list[str] = []
    for sim in opposed:
        if sim.stance > -0.2 or len(objections) >= 3:
            break
        line = _OPPOSE_LINES[sim.top_harm][0].format(place=place, group=sim.label)
        if line not in objections:
            objections.append(line)

    mitigations: list[str] = []
    for impact in flagged[:3]:
        gap = impact.gap or {}
        worst = sorted(I, key=lambda i: -(gap.get(i, 0.0) if i in _HIGHER_IS_WORSE else -gap.get(i, 0.0)))
        for indicator in (impact.flagged_indicators or worst)[:2]:
            text = _MITIGATION[indicator].format(group=_GROUP_LABEL[impact.group])
            if text not in mitigations:
                mitigations.append(text)
    if not mitigations:
        mitigations.append(
            "Pilot the change for one term and re-run this simulation with real survey feedback."
            if cwi_change >= 0
            else "Phase the change in gradually and check in with affected students mid-semester."
        )

    direction = "improves" if cwi_change > 0.002 else "lowers" if cwi_change < -0.002 else "barely moves"
    who = ", ".join(_GROUP_LABEL[g] for g in most_affected[:2])
    headline = f"“{decision.title}” {direction} campus wellbeing ({cwi_change:+.3f} CWI)"
    if who:
        headline += f"; hardest hit: {who} students."
    elif most_helped:
        headline += f"; biggest gains for {', '.join(_GROUP_LABEL[g] for g in most_helped[:2])} students."
    else:
        headline += "; no group is disproportionately harmed."
    return DecisionBrief(
        headline=headline,
        cwi_change=cwi_change,
        support_share=support,
        oppose_share=oppose,
        most_affected=most_affected,
        most_helped=most_helped,
        objections=objections,
        mitigations=mitigations,
        caveat=(
            "Illustrative foresight, not a prediction: fictional students, hand-set pressure values "
            "and keyword rules. Use it to decide whom to consult, not instead of consulting them."
        ),
    )
