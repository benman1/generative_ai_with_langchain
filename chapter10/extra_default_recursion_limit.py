"""Extra (repo only): how long a looping agent runs with no limits set.

LangGraph's default recursion_limit is high enough that a loop on a trivial
node runs for tens of seconds before GraphRecursionError. Slow on purpose:
161 seconds on a loaded 16 GB laptop (langgraph 1.2.16, limit 9999).
"""

import time

from langchain.agents import create_agent
from langgraph.errors import GraphRecursionError

from common import looping_model
from travel import search_policy

agent = create_agent(looping_model("search_policy", topic="refunds"), tools=[search_policy])
start = time.perf_counter()
try:
    agent.invoke({"messages": [("user", "Look up refunds")]})
except GraphRecursionError as error:
    print(f"{time.perf_counter() - start:.0f} s:", str(error)[:60], flush=True)
