"""Read an agent's trajectory (which tools it called, with what arguments) from its messages."""

import subprocess
from urllib.parse import urlparse

from langchain.agents import create_agent
from langchain_core.messages import ToolMessage
from langchain_core.tools import tool


@tool
def ping(url: str, return_error: bool = False) -> str:
    """Ping the fully specified url. Must include https:// in the url."""
    hostname = urlparse(url).netloc
    completed = subprocess.run(["ping", "-c", "1", hostname], capture_output=True, text=True)
    if return_error and completed.returncode != 0:
        return completed.stderr
    return completed.stdout


def trajectory(out: dict) -> list[dict]:
    """Pair every tool call the model made with the output it got back."""
    done = {
        m.tool_call_id: m.content
        for m in out["messages"]
        if isinstance(m, ToolMessage)
    }
    steps = []
    for m in out["messages"]:
        for c in getattr(m, "tool_calls", []):
            output = done.get(c["id"])
            steps.append(
                {"tool": c["name"], "args": c["args"], "output": output}
            )
    return steps


if __name__ == "__main__":
    from langchain.chat_models import init_chat_model

    agent = create_agent(init_chat_model("anthropic:claude-haiku-5-5"), tools=[ping])
    result = agent.invoke(
        {"messages": [("user", "What's the latency like for https://langchain.com?")]}
    )
    print(result["messages"][-1].text)
    for step in trajectory(result):
        print(step)
