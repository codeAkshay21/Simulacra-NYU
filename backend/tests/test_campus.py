import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from main import app
from models.campus import CampusIndicator, CampusIndicators, EquityGroup, StudentAgent
from services.equity import build_equity_report, campus_wellbeing_index
from services.population import NYU_UNDERGRAD, sample_population


def test_preset_catalog():
    with TestClient(app) as client:
        campuses = client.get("/presets/campuses")
        scenarios = client.get("/presets/scenarios")

    assert campuses.status_code == 200
    assert {c["id"] for c in campuses.json()} == {"nyu_tandon", "nyu_wsq", "nyu_abu_dhabi", "nyu_shanghai"}
    assert all(c["calibration"] == "illustrative" for c in campuses.json())
    assert scenarios.status_code == 200
    assert {scenario["id"] for scenario in scenarios.json()} == {
        "housing-rate-increase",
        "earlier-dining-close",
        "in-person-lectures",
        "library-overnight-close",
        "lab-fee",
        "commuter-lounge",
    }
    assert all(scenario["illustrative"] for scenario in scenarios.json())


def test_population_preview_is_seeded_and_validated():
    path = "/presets/campuses/nyu_wsq/population"
    with TestClient(app) as client:
        first = client.get(path, params={"seed": 42, "count": 50})
        repeated = client.get(path, params={"seed": 42, "count": 50})
        different = client.get(path, params={"seed": 43, "count": 50})

        assert client.get(path, params={"count": 9}).status_code == 422
        assert client.get(path, params={"count": 51}).status_code == 422
        assert client.get(path, params={"seed": -1}).status_code == 422
        assert client.get("/presets/campuses/missing/population").status_code == 404

    assert first.status_code == repeated.status_code == different.status_code == 200
    assert first.json() == repeated.json()
    assert first.json()["students"] != different.json()["students"]
    students = first.json()["students"]
    assert len({student["id"] for student in students}) == 50
    assert len({student["name"] for student in students}) == 50
    assert first.json()["group_counts"]["low_income"] == sum(
        student["income_band"] == "low" for student in students
    )


def test_campus_wellbeing_index_respects_weights_and_directions():
    indicators = CampusIndicators(
        financial_stress=0.3,
        academic_risk=0.4,
        wellbeing=0.6,
        belonging=0.8,
        trust_in_admin=0.9,
        intent_to_leave=0.1,
    )
    assert campus_wellbeing_index(indicators) == pytest.approx(0.725)
    with pytest.raises(ValidationError):
        CampusIndicators(wellbeing=1.01)


def test_equity_flags_harmful_gaps_at_threshold_and_suppresses_small_groups():
    students = [
        StudentAgent(
            id=f"student_{i}",
            name=f"Student {i}",
            school="CAS",
            year="junior",
            role="undergrad_domestic",
            income_band="low" if i < 3 else "middle",
            aid_status="partial_aid",
            housing="nyu_residence",
            first_gen=i < 2,
        )
        for i in range(6)
    ]
    current = {
        student.id: (
            CampusIndicators(financial_stress=0.7, wellbeing=0.3, academic_risk=0.2)
            if student.income_band == "low"
            else CampusIndicators()
        )
        for student in students
    }

    report = build_equity_report(students, current)
    groups = {group.group: group for group in report.groups}
    low_income = groups[EquityGroup.LOW_INCOME]
    assert report.campus_delta[CampusIndicator.FINANCIAL_STRESS] == pytest.approx(0.10)
    assert low_income.status == "evaluated"
    assert low_income.gap is not None
    assert low_income.gap[CampusIndicator.WELLBEING] == pytest.approx(-0.10)
    assert low_income.flagged_indicators == [
        CampusIndicator.FINANCIAL_STRESS,
        CampusIndicator.WELLBEING,
    ]
    assert groups[EquityGroup.CAMPUS_RESIDENT].flagged_indicators == []
    assert groups[EquityGroup.FIRST_GEN].n == 2
    assert groups[EquityGroup.FIRST_GEN].status == "insufficient_sample"
    assert groups[EquityGroup.FIRST_GEN].delta is None
    assert groups[EquityGroup.FIRST_GEN].flagged_indicators == []


def test_equity_requires_scores_for_the_same_roster():
    students = sample_population(NYU_UNDERGRAD, seed=42, count=10).students
    current = {student.id: student.indicators for student in students[1:]}

    with pytest.raises(ValueError, match="exactly one current score"):
        build_equity_report(students, current)
