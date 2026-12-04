"""L24: erase one user. delete_thread clears checkpoints but not the store."""

# listing:start
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.store.memory import InMemoryStore


class State(TypedDict):
    q: str


graph = StateGraph(State)
graph.add_node("shout", lambda s: {"q": s["q"].upper()})
graph.add_edge(START, "shout")
graph.add_edge("shout", END)
saver, store = InMemorySaver(), InMemoryStore()
app = graph.compile(checkpointer=saver, store=store)
config = {"configurable": {"thread_id": "u1"}}
app.invoke({"q": "my email is ana@example.com"}, config)
store.put(("users", "u1"), "profile", {"email": "ana@example.com"})
# listing:end

# listing:start
def remains():
    return (saver.get_tuple(config) is not None,
            store.get(("users", "u1"), "profile") is not None)


print("before:", remains())
saver.delete_thread("u1")
print("after delete_thread (checkpoint, store):", remains())
store.delete(("users", "u1"), "profile")
print("after store.delete (checkpoint, store):", remains())
# listing:end
