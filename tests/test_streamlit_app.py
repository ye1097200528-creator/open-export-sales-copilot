from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


def _click(app: AppTest, label: str) -> None:
    matches = [button for button in app.button if button.label == label]
    assert matches, "missing button {!r}; found {!r}".format(
        label, [button.label for button in app.button]
    )
    matches[0].click().run()
    assert not app.exception


def test_guided_journey_finishes_without_external_effects() -> None:
    app = AppTest.from_file(str(APP_PATH), default_timeout=30).run()
    assert not app.exception

    _click(app, "Capture synthetic lead")
    _click(app, "Prepare qualification")
    _click(app, "Create email and social drafts")
    _click(app, "Continue to privacy & risk review")
    _click(app, "Record risk review")

    review = [box for box in app.checkbox if box.label.startswith("I reviewed")]
    assert len(review) == 1
    review[0].set_value(True).run()
    assert not app.exception

    _click(app, "Approve mock-only run")
    _click(app, "Run 3 local previews")
    _click(app, "Complete synthetic journey")

    assert app.session_state["audit_finalized"] is True
    assert app.session_state["approved"] is True
    assert len(app.session_state["audit_events"]) == 9
    assert all(
        event["external_effect"] == "none"
        for event in app.session_state["audit_events"]
    )
