import sqlite3
import sys
from pathlib import Path

from langchain_core.messages import AIMessage
from langgraph.checkpoint.sqlite import SqliteSaver

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "custom"))

from router_graph import build_graph  # noqa: E402
from test_agent import ScriptedModel  # noqa: E402


class Counting(ScriptedModel):
    calls: int = 0

    def _generate(self, messages, *args, **kwargs):
        object.__setattr__(self, "calls", self.calls + 1)
        return super()._generate(messages, *args, **kwargs)


def test_routine_status_request_never_reaches_the_model():
    model = Counting(messages=iter([AIMessage("unused")]))
    out = build_graph(model).invoke(
        {"messages": [("user", "What's the status of booking MR4821?")]}
    )
    assert out["messages"][-1].content == "Booking MR4821: Confirmed, LHR to KEF, 14 March."
    assert model.calls == 0


def test_other_requests_still_go_to_the_model():
    model = Counting(messages=iter([AIMessage("Try the flexible fare.")]))
    out = build_graph(model).invoke({"messages": [("user", "Which fare should I pick?")]})
    assert out["messages"][-1].content == "Try the flexible fare."
    assert model.calls == 1


def test_unknown_reference_falls_through_to_the_model():
    model = Counting(messages=iter([AIMessage("I can't find that booking.")]))
    build_graph(model).invoke({"messages": [("user", "Status of booking ZZ9999?")]})
    assert model.calls == 1


def test_conversation_survives_a_restart_when_the_checkpointer_is_a_database(tmp_path):
    db = tmp_path / "threads.sqlite"
    config = {"configurable": {"thread_id": "customer-7"}}

    first = build_graph(None, SqliteSaver(sqlite3.connect(db, check_same_thread=False)))
    first.invoke({"messages": [("user", "What's the status of booking MR4821?")]}, config)

    # a new process: a new connection and a new graph object, the same file
    second = build_graph(None, SqliteSaver(sqlite3.connect(db, check_same_thread=False)))
    messages = second.get_state(config).values["messages"]
    assert [m.type for m in messages] == ["human", "ai"]
