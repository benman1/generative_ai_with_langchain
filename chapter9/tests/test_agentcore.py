import sys
from pathlib import Path

import pytest

pytest.importorskip("bedrock_agentcore")

from starlette.testclient import TestClient  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "agentcore"))

from app import app  # noqa: E402


@pytest.fixture
def client():
    return TestClient(app)


def test_ping_answers_for_the_runtime_health_check(client):
    assert client.get("/ping").status_code == 200


def test_invocation_returns_the_agent_answer_and_keeps_the_session(client):
    headers = {"X-Amzn-Bedrock-AgentCore-Runtime-Session-Id": "s" * 33}
    ask = {"prompt": "What does a change cost?"}
    first = client.post("/invocations", json=ask, headers=headers)
    second = client.post("/invocations", json={"prompt": "And a second one?"}, headers=headers)
    assert "40 GBP" in first.json()["answer"]
    other = client.post(
        "/invocations",
        json=ask,
        headers={"X-Amzn-Bedrock-AgentCore-Runtime-Session-Id": "t" * 33},
    )
    assert (first.json()["messages_in_session"], second.json()["messages_in_session"]) == (2, 4)
    assert other.json()["messages_in_session"] == 2
