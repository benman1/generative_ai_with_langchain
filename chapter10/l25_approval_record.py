"""L25: what a human approval leaves in the checkpoint."""

# listing:start
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from common import call, say, scripted
from travel import issue_refund

saver = InMemorySaver()
model = scripted(call("issue_refund", booking="B7", amount=900),
                 say("Done."))
review = HumanInTheLoopMiddleware({"issue_refund": True})
agent = create_agent(model, tools=[issue_refund], checkpointer=saver,
                     middleware=[review])
config = {"configurable": {"thread_id": "t1"}}
agent.invoke({"messages": [("user", "Refund B7")]}, config)
agent.invoke(Command(resume={"decisions": [{"type": "approve"}]}), config)
# listing:end

# listing:start
writes = [w for c in saver.list(config) for w in c.pending_writes or []]
approvals = [v for _, channel, v in writes if channel == "__resume__"]
print("stored approval:", approvals[0])
# listing:end
