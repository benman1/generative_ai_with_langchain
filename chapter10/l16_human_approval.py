"""L16: human approval for refunds above 200 EUR, with a `when` predicate."""

# listing:start
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command

from common import call, say, scripted
from travel import REFUNDS, issue_refund

rule = {"allowed_decisions": ["approve", "reject"],
        "when": lambda request: request.tool_call["args"]["amount"] > 200}
review = HumanInTheLoopMiddleware({"issue_refund": rule})


def ask(model, text, thread):
    agent = create_agent(model, tools=[issue_refund], middleware=[review],
                         checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": thread}}
    out = agent.invoke({"messages": [("user", text)]}, config)
    return agent, config, out
# listing:end


if __name__ == "__main__":
    # listing:start
    small = scripted(call("issue_refund", booking="B1", amount=90),
                     say("Done."))
    ask(small, "Refund B1", "t1")
    print("90 EUR, no pause, refunds:", REFUNDS)
    large = scripted(call("issue_refund", booking="B7", amount=900),
                     say("Done."))
    agent, config, out = ask(large, "Refund B7", "t2")
    print("900 EUR paused:", "__interrupt__" in out, "| refunds:", REFUNDS)
    decision = {"decisions": [{"type": "approve"}]}
    agent.invoke(Command(resume=decision), config)
    print("after approval:", REFUNDS)
    # listing:end
