import json
from pathlib import Path

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "examples"
    / "synthetic"
    / "daily-workbench.json"
)


def _load_fixture():
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


def test_daily_workbench_disables_every_external_capability() -> None:
    fixture = _load_fixture()
    assert fixture["external_switches"] == {
        "network_enabled": False,
        "crawler_enabled": False,
        "contact_enabled": False,
        "scheduler_enabled": False,
        "timer_enabled": False,
        "send_enabled": False,
        "post_enabled": False,
        "crm_write_enabled": False,
    }
    assert all(value is False for value in fixture["external_switches"].values())


def test_daily_workbench_contains_two_one_shot_policy_gated_automations() -> None:
    fixture = _load_fixture()
    workstreams = {item["id"]: item for item in fixture["workstreams"]}

    assert set(workstreams) == {
        "automated-daily-prospecting",
        "policy-gated-crm-marketing-automation",
    }
    assert (
        workstreams["automated-daily-prospecting"]["mode"]
        == "one_shot_policy_gated_automation"
    )
    assert (
        workstreams["policy-gated-crm-marketing-automation"]["mode"]
        == "one_shot_policy_gated_automation"
    )
    assert "no live crawling" in workstreams["automated-daily-prospecting"]["boundary"]
    assert "no live contact" in workstreams["policy-gated-crm-marketing-automation"][
        "boundary"
    ]


def test_daily_workbench_automates_normal_items_and_hands_off_exceptions() -> None:
    runtime = _load_fixture()["automation_runtime"]
    assert runtime["trigger"] == "one_shot_synthetic_run"
    assert "continues automatically" in runtime["normal_path"]
    assert "human handoff" in runtime["exception_path"]
    for reason in ("anomaly", "insufficient evidence", "unsubscribe", "system risk"):
        assert reason in runtime["exception_path"]
    assert runtime["live_side_effects"] is False
