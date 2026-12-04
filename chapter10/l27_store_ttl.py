"""L27 (repo only): store TTL is not in memory, and SQLite needs sweep_ttl()."""

import time

from langgraph.store.memory import InMemoryStore
from langgraph.store.sqlite import SqliteStore

try:
    InMemoryStore().put(("m",), "k", {"v": 1}, ttl=1)
except NotImplementedError as error:
    print("InMemoryStore ttl ->", type(error).__name__)

ttl = {"default_ttl": 0.01, "refresh_on_read": False}
with SqliteStore.from_conn_string(":memory:", ttl=ttl) as store:
    store.setup()
    store.put(("m",), "k", {"v": 1})
    print("before sleep:", store.get(("m",), "k") is not None)
    time.sleep(1.5)
    print("after 1.5 s, before sweep:", store.get(("m",), "k") is not None)
    store.sweep_ttl()
    print("after sweep_ttl:", store.get(("m",), "k") is not None)
