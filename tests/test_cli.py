import json

from export_sales_copilot.cli import main, run_demo


def test_demo_defaults_to_plan_only():
    output = run_demo(approve=False)
    assert output["mode"] == "dry_run"
    assert output["approval_required"] is True
    assert output["external_delivery"] is False
    assert "plan" in output
    assert "manifest" not in output
    assert "state" not in output
    assert "audit" not in output


def test_demo_approve_executes_only_mock_adapters():
    output = run_demo(approve=True)
    assert output["mode"] == "mock_approved"
    assert output["external_delivery"] is False
    assert output["state"]["stage"] == "completed"
    assert all(result["adapter"] == "mock" for result in output["state"]["results"].values())
    assert output["audit"][-1]["decision"] == "completed_mock_only"


def test_cli_emits_valid_json(capsys):
    assert main(["demo"]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["mode"] == "dry_run"


def test_cli_approve_flag_is_explicit(capsys):
    assert main(["demo", "--approve"]) == 0
    output = json.loads(capsys.readouterr().out)
    assert output["manifest"]["decision"] == "approved"
    assert output["external_delivery"] is False
