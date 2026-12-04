"""L2 and L7: an agent that loops, and the call limit that stops it."""

# listing:start
from langchain.agents import create_agent
from langgraph.errors import GraphRecursionError

from common import looping_model
from travel import search_policy

ask = {"messages": [("user", "Look up refunds")]}
loop = looping_model("search_policy", topic="refunds")
agent = create_agent(loop, tools=[search_policy])
try:
    agent.invoke(ask, {"recursion_limit": 6})
except GraphRecursionError:
    print("no limit: GraphRecursionError after 6 steps")
# listing:end

# listing:start
from langchain.agents.middleware import ModelCallLimitMiddleware

limit = ModelCallLimitMiddleware(run_limit=3, exit_behavior="end")
capped = create_agent(looping_model("search_policy", topic="refunds"),
                      tools=[search_policy], middleware=[limit])
print("capped:", capped.invoke(ask)["messages"][-1].content)
# listing:end
