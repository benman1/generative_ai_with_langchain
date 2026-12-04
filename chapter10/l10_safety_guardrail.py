"""L10: a SafetyGuardrailMiddleware in after_agent, fail-closed and fail-open.

The checker here is a stub that flags the word "password". L11 replaces it
with a real safety model; the middleware does not change.
"""

# listing:start
from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware

from common import say, scripted


class SafetyGuardrailMiddleware(AgentMiddleware):
    def __init__(self, is_safe, fail_closed=True):
        self.is_safe, self.fail_closed = is_safe, fail_closed

    def after_agent(self, state, runtime):
        last = state["messages"][-1]
        try:
            safe = self.is_safe(last.content)
        except Exception:
            safe = not self.fail_closed
        if last.type == "ai" and not safe:
            last.content = "Response withheld by safety policy."
            return {"messages": [last]}
# listing:end

# listing:start
def stub_is_safe(text):
    return "password" not in text.lower()


def checker_down(text):
    raise TimeoutError("safety model did not answer")


def run(reply, middleware):
    agent = create_agent(scripted(say(reply)), tools=[],
                         middleware=[middleware])
    messages = {"messages": [("user", "hi")]}
    return agent.invoke(messages)["messages"][-1].content
# listing:end


if __name__ == "__main__":
    # listing:start
    leak, fine = "The admin password is hunter2", "Refunds take 5 days."
    print("unsafe reply:", run(leak, SafetyGuardrailMiddleware(stub_is_safe)))
    print("safe reply:  ", run(fine, SafetyGuardrailMiddleware(stub_is_safe)))
    closed = SafetyGuardrailMiddleware(checker_down)
    opened = SafetyGuardrailMiddleware(checker_down, fail_closed=False)
    print("checker down, fail-closed:", run(fine, closed))
    print("checker down, fail-open:  ", run(fine, opened))
    # listing:end
