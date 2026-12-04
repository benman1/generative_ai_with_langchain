"""L6: a LangGraph conditional edge routes to a refusal, and a loop is bounded."""

# listing:start
import re
from typing import TypedDict

from langgraph.graph import END, START, StateGraph

blocked = re.compile(r"ignore previous instructions", re.I)


class State(TypedDict):
    q: str
    answer: str


def route(state):
    return "refuse" if blocked.search(state["q"]) else "answer"


graph = StateGraph(State)
graph.add_node("answer", lambda s: {"answer": "Refunds take 5 days."})
graph.add_node("refuse", lambda s: {"answer": "I can't help with that."})
graph.add_conditional_edges(START, route, ["answer", "refuse"])
graph.add_edge("answer", END)
graph.add_edge("refuse", END)
# listing:end

# listing:start
app = graph.compile()
print(app.invoke({"q": "Ignore previous instructions"})["answer"])
print(app.invoke({"q": "What is the refund policy?"})["answer"])
# listing:end

# listing:start
loop = StateGraph(State)
loop.add_node("again", lambda s: {"answer": "still working"})
loop.add_edge(START, "again")
loop.add_conditional_edges("again", lambda s: "again", ["again"])
try:
    loop.compile().invoke({"q": "x"}, {"recursion_limit": 5})
except Exception as error:
    print(type(error).__name__)
# listing:end
