"""A graph that answers routine requests with code and sends the rest to the model."""

import re
from typing import TypedDict

from langchain.agents import create_agent
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from typing_extensions import Annotated

BOOKINGS = {"MR4821": "Confirmed, LHR to KEF, 14 March"}
REFERENCE = re.compile(r"\b(?:status|booking)\b.*\b([A-Z]{2}\d{4})\b", re.I)


class State(TypedDict):
    messages: Annotated[list, add_messages]


def route(state: State) -> str:
    """Choose a branch with a regular expression: no model call, no tokens, no latency."""
    match = REFERENCE.search(state["messages"][-1].text)
    return "lookup" if match and match.group(1).upper() in BOOKINGS else "agent"


def lookup(state: State) -> dict:
    reference = REFERENCE.search(state["messages"][-1].text).group(1).upper()
    return {"messages": [("ai", f"Booking {reference}: {BOOKINGS[reference]}.")]}


def build_graph(model, checkpointer=None):
    agent = create_agent(model, system_prompt="You are a concise travel assistant.")
    graph = StateGraph(State)
    graph.add_node("lookup", lookup)
    graph.add_node("agent", agent)
    graph.add_conditional_edges(START, route, ["lookup", "agent"])
    graph.add_edge("lookup", END)
    graph.add_edge("agent", END)
    return graph.compile(checkpointer=checkpointer)
