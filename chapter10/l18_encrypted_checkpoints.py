"""L18: encrypt checkpoints at rest with EncryptedSerializer.

In production the key comes from a secrets manager; os.urandom stands in.
"""

# listing:start
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class State(TypedDict):
    q: str


graph = StateGraph(State)
graph.add_node("echo", lambda s: {"q": s["q"]})
graph.add_edge(START, "echo")
graph.add_edge("echo", END)
# listing:end

# listing:start
import os
import sqlite3

from langgraph.checkpoint.serde.encrypted import EncryptedSerializer
from langgraph.checkpoint.sqlite import SqliteSaver

serde = EncryptedSerializer.from_pycryptodome_aes(key=os.urandom(32))
conn = sqlite3.connect(":memory:", check_same_thread=False)
app = graph.compile(checkpointer=SqliteSaver(conn, serde=serde))
config = {"configurable": {"thread_id": "a"}}
app.invoke({"q": "my card is 4111 1111 1111 1111"}, config)
row = conn.execute("SELECT type, checkpoint FROM checkpoints")
kind, blob = row.fetchone()
print("stored type:", kind, "| card number in the file:", b"4111" in blob)
# listing:end

# listing:start
other = EncryptedSerializer.from_pycryptodome_aes(key=os.urandom(32))
try:
    other.loads_typed((kind, blob))
except ValueError as error:
    print("wrong key:", error)
# listing:end
