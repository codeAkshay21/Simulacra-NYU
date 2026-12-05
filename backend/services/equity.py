from collections.abc import Mapping, Sequence
from math import fsum, isclose
from statistics import fmean

from models.campus import (
    CampusIndicator,
    CampusIndicators,
    EquityGroup,
    EquityReport,
    GroupImpact,
    IndicatorDelta,
    StudentAgent,
)

CWI_WEIGHTS = {
    CampusIndicator.FINANCIAL_STRESS: 0.20,
    CampusIndicator.ACADEMIC_RISK: 0.20,
    CampusIndicator.WELLBEING: 0.20,
    CampusIndicator.BELONGING: 0.15,
    CampusIndicator.TRUST_IN_ADMIN: 0.10,
    CampusIndicator.INTENT_TO_LEAVE: 0.15,
}
_HIGHER_IS_WORSE = {
    CampusIndicator.FINANCIAL_STRESS,
    CampusIndicator.ACADEMIC_RISK,
    CampusIndicator.INTENT_TO_LEAVE,
}
MIN_GROUP_SIZE = 3
EQUITY_THRESHOLD = 0.10


def campus_wellbeing_index(indicators: CampusIndicators) -> float:
    contributions: list[float] = []
    for indicator, score in indicators.as_scores().items():
        wellbeing_score = 1 - score if indicator in _HIGHER_IS_WORSE else score
        contributions.append(CWI_WEIGHTS[indicator] * wellbeing_score)
    return fsum(contributions)


def _indicator_delta(before: CampusIndicators, after: CampusIndicators) -> IndicatorDelta:
    before_scores = before.as_scores()
    delta: IndicatorDelta = {
        indicator: score - before_scores[indicator] for indicator, score in after.as_scores().items()
    }
    delta["cwi"] = campus_wellbeing_index(after) - campus_wellbeing_index(before)
    return delta


def _mean_delta(deltas: Sequence[IndicatorDelta]) -> IndicatorDelta:
    return {indicator: fmean(delta[indicator] for delta in deltas) for indicator in deltas[0]}


def _is_harmful_gap(indicator: CampusIndicator, gap: float) -> bool:
    harm = gap if indicator in _HIGHER_IS_WORSE else -gap
    return harm > EQUITY_THRESHOLD or isclose(harm, EQUITY_THRESHOLD, rel_tol=0, abs_tol=1e-12)


def build_equity_report(
    students: Sequence[StudentAgent], current: Mapping[str, CampusIndicators]
) -> EquityReport:
    """Compare paired scores using the original, unweighted synthetic roster."""
    student_ids = {student.id for student in students}
    if not students or len(student_ids) != len(students) or student_ids != set(current):
        raise ValueError("Provide exactly one current score for each student in a nonempty roster.")

    deltas = {student.id: _indicator_delta(student.indicators, current[student.id]) for student in students}
    campus_delta = _mean_delta(list(deltas.values()))
    group_deltas: dict[EquityGroup, list[IndicatorDelta]] = {group: [] for group in EquityGroup}
    for student in students:
        for group in student.equity_groups:
            group_deltas[group].append(deltas[student.id])

    impacts: list[GroupImpact] = []
    for group, members in group_deltas.items():
        if len(members) < MIN_GROUP_SIZE:
            impacts.append(GroupImpact(group=group, n=len(members), status="insufficient_sample"))
            continue
        delta = _mean_delta(members)
        gap: IndicatorDelta = {
            indicator: change - campus_delta[indicator] for indicator, change in delta.items()
        }
        flags = [
            indicator for indicator in CampusIndicator if _is_harmful_gap(indicator, gap[indicator])
        ]
        impacts.append(
            GroupImpact(
                group=group,
                n=len(members),
                status="evaluated",
                delta=delta,
                gap=gap,
                flagged_indicators=flags,
            )
        )
    return EquityReport(campus_delta=campus_delta, groups=impacts)
