"""Send a few traced runs of a tool-calling agent to LangSmith, with no model API key.

    export LANGSMITH_TRACING=true LANGSMITH_API_KEY=... LANGSMITH_PROJECT=chapter9
    python langsmith_trace_demo.py

The model is scripted, so each run is the same two model calls and one tool call, which makes the
trace tree in LangSmith easy to read and the monitoring charts easy to fill. Without the
environment variables the script still runs and prints the answers.
"""

from itertools import count

from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool

FEES = {"LHR-KEF": "40 GBP", "LHR-ARN": "55 GBP"}


@tool
def get_fee(route: str) -> str:
    """Return the change fee for a route such as LHR-KEF."""
    return f"{route}: {FEES[route]}" if route in FEES else f"No fee is listed for {route}."


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def turns():
    for n in count(1):
        call = {"name": "get_fee", "args": {"route": "LHR-KEF"}, "id": f"call-{n}"}
        yield AIMessage("", tool_calls=[call])
        yield AIMessage(f"The change fee on LHR-KEF is 40 GBP. (run {n})")


agent = create_agent(ScriptedModel(messages=turns()), tools=[get_fee])

if __name__ == "__main__":
    for _ in range(5):
        out = agent.invoke({"messages": [("user", "What does a change cost on LHR-KEF?")]})
        print(out["messages"][-1].text)
