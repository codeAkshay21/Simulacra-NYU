import pytest
from fastapi.testclient import TestClient

from main import app
from models.campus import EquityGroup
from models.campus_run import FACILITY_ROLES, CampusRun, CampusRunRequest, DecisionInput
from routers.scenarios import PRESET_IDS, scenario_text, scenarios_for
from services.campus_map import MAPS
from services.campus_sim import PRESET_PROFILES, classify_decision, run_campus_simulation
from services.population import POPULATION_MODELS

CAMPUSES = ("nyu_tandon", "nyu_wsq", "nyu_abu_dhabi", "nyu_shanghai")


def _run(campus_id: str = "nyu_tandon", seed: int = 42, **decision: str) -> CampusRun:
    request = CampusRunRequest(campus_id=campus_id, decision=DecisionInput(**decision), seed=seed)
    return run_campus_simulation(request, scenario_text(campus_id))


def test_every_campus_has_a_full_map_and_population():
    assert set(MAPS) == set(POPULATION_MODELS) == set(CAMPUSES)
    assert set(PRESET_IDS) == set(PRESET_PROFILES)
    for campus_id, campus_map in MAPS.items():
        roles = [location.role for location in campus_map.locations if location.role]
        assert sorted(roles) == sorted(FACILITY_ROLES), campus_id
        ids = [location.id for location in campus_map.locations]
        assert len(ids) == len(set(ids))
        for location in campus_map.locations:
            assert location.x + location.w <= campus_map.width
            assert location.y + location.h <= campus_map.height


def test_presets_are_worded_for_each_campus():
    tandon = {s.id: s for s in scenarios_for("nyu_tandon")}
    wsq = {s.id: s for s in scenarios_for("nyu_wsq")}
    assert "Bern Dibner Library" in tandon["library-overnight-close"].title
    assert "Bobst Library" in wsq["library-overnight-close"].title
    assert wsq["library-overnight-close"].facility_id == "bobst"
    assert all("{" not in s.title + s.description for c in CAMPUSES for s in scenarios_for(c))


def test_run_is_deterministic_per_seed():
    first = _run(preset_id="lab-fee")
    again = _run(preset_id="lab-fee")
    other = _run(preset_id="lab-fee", seed=7)
    assert first.model_dump() == again.model_dump()
    assert first.model_dump() != other.model_dump()


@pytest.mark.parametrize("campus_id", CAMPUSES)
def test_run_shape_and_locations_are_valid_on_every_campus(campus_id):
    run = _run(campus_id, preset_id="housing-rate-increase")
    location_ids = {location.id for location in run.map.locations}
    assert run.campus.id == campus_id
    assert run.decision.facility_id == run.map.by_role()["residence"].id
    assert len(run.weeks) == 12
    assert {week.phase for week in run.weeks} == {"announcement", "adjustment", "settling"}
    for week in run.weeks:
        assert set(week.students) == {student.id for student in run.students}
        assert all(state.location_id in location_ids for state in week.students.values())
        assert all(event.location_id in location_ids for event in week.events)
    assert run.weeks[-1].campus.aware > run.weeks[0].campus.aware
    assert run.brief.cwi_change < 0


def test_campus_population_shapes_results():
    abu_dhabi = _run("nyu_abu_dhabi", preset_id="housing-rate-increase")
    assert {s.school for s in abu_dhabi.students} == {"NYU Abu Dhabi"}
    assert sum(s.international for s in abu_dhabi.students) > len(abu_dhabi.students) / 2
    wsq = _run("nyu_wsq", preset_id="housing-rate-increase")
    assert "Tandon" not in {s.school for s in wsq.students}


def test_harmful_preset_flags_the_targeted_groups():
    run = _run(preset_id="housing-rate-increase")
    assert run.brief.cwi_change < 0
    assert EquityGroup.LOW_INCOME in run.brief.most_affected
    assert run.brief.oppose_share > run.brief.support_share
    assert run.brief.mitigations and run.brief.objections
    assert any(event.type == "protest" for week in run.weeks for event in week.events)


def test_helpful_preset_improves_wellbeing_without_protest():
    run = _run(preset_id="commuter-lounge")
    assert run.brief.cwi_change > 0
    assert run.brief.support_share > run.brief.oppose_share
    assert EquityGroup.COMMUTER in run.brief.most_helped
    assert not any(event.type == "protest" for week in run.weeks for event in week.events)


@pytest.mark.parametrize(
    ("campus_id", "title", "facility", "channel", "harmful"),
    [
        ("nyu_tandon", "Cut wellness counselling hours in half", "services", "wellness", True),
        ("nyu_tandon", "Raise the late library fine to $20", "dibner", "cost", True),
        ("nyu_tandon", "Extend dining hall hours to midnight", "dining", "access", False),
        ("nyu_tandon", "Waive the MakerSpace fee for students on aid", "rogers", "cost", False),
        ("nyu_wsq", "Close Bobst at 10pm on weekends", "bobst", "access", True),
        ("nyu_wsq", "Cut wellness counselling hours in half", "health", "wellness", True),
        ("nyu_abu_dhabi", "Reduce shuttle buses to the city", "bus", "commute", True),
        ("nyu_shanghai", "Cut the residence hall shuttle frequency", "residence", "housing", True),
    ],
)
def test_free_text_decisions_are_classified(campus_id, title, facility, channel, harmful):
    profile = classify_decision(title, "", None, MAPS[campus_id])
    assert profile.facility_id == facility
    assert channel in profile.channels
    harmful_shift = (
        profile.base.get("financial_stress", 0)
        + profile.base.get("academic_risk", 0)
        - profile.base.get("wellbeing", 0)
        - profile.base.get("belonging", 0)
        - profile.base.get("trust_in_admin", 0)
    )
    assert (harmful_shift > 0) is harmful, profile


def test_campus_api():
    with TestClient(app) as client:
        campuses = client.get("/presets/campuses").json()
        assert {c["id"] for c in campuses} == set(CAMPUSES)
        assert all(c["tagline"] for c in campuses)
        for campus_id in CAMPUSES:
            assert client.get(f"/campus/maps/{campus_id}").status_code == 200
        assert client.get("/campus/maps/nyu_paris").status_code == 404
        assert client.get("/presets/scenarios", params={"campus_id": "nyu_paris"}).status_code == 404
        ad = client.get("/presets/scenarios", params={"campus_id": "nyu_abu_dhabi"}).json()
        assert any("NYUAD Library" in s["title"] for s in ad)

        ok = client.post(
            "/campus/runs",
            json={"campus_id": "nyu_wsq", "decision": {"preset_id": "library-overnight-close"}, "count": 12},
        )
        assert ok.status_code == 200
        assert len(ok.json()["students"]) == 12
        assert ok.json()["decision"]["facility_id"] == "bobst"

        custom = client.post(
            "/campus/runs", json={"decision": {"title": "Close the dining hall on Sundays"}, "count": 10}
        )
        assert custom.status_code == 200
        assert custom.json()["decision"]["source"] == "keywords"
        assert custom.json()["decision"]["facility_id"] == "dining"

        assert client.post("/campus/runs", json={"decision": {}}).status_code == 422
        assert client.post("/campus/runs", json={"decision": {"preset_id": "nope"}}).status_code == 404
        assert (
            client.post("/campus/runs", json={"decision": {"title": "x", "facility_id": "moon"}}).status_code
            == 422
        )
        assert (
            client.post("/campus/runs", json={"campus_id": "nyu_paris", "decision": {"title": "x"}}).status_code
            == 404
        )
