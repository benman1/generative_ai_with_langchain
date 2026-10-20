import subprocess
import sys
from pathlib import Path

from langchain.agents import create_agent
from langchain_core.messages import AIMessage
from test_agent import scripted

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tracing  # noqa: E402


def test_trajectory_pairs_each_tool_call_with_its_output(monkeypatch):
    seen = []

    def fake_run(command, **kwargs):
        seen.append(command)
        return subprocess.CompletedProcess(command, 0, stdout="time=13.7 ms", stderr="")

    monkeypatch.setattr(tracing.subprocess, "run", fake_run)
    call = {"name": "ping", "args": {"url": "https://langchain.com"}, "id": "c1"}
    agent = create_agent(
        scripted(AIMessage("", tool_calls=[call]), AIMessage("About 14 ms.")), tools=[tracing.ping]
    )
    result = agent.invoke({"messages": [("user", "latency for langchain.com?")]})
    assert tracing.trajectory(result) == [
        {"tool": "ping", "args": {"url": "https://langchain.com"}, "output": "time=13.7 ms"}
    ]
    assert seen == [["ping", "-c", "1", "langchain.com"]]
