"""L8: PIIMiddleware with three strategies, and the output switch."""

# listing:start
from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware

from common import say, scripted

TEXT = "Mail jane.doe@example.com, card 4111 1111 1111 1111"


def seen_by_model(middleware, reply="ok"):
    agent = create_agent(scripted(say(reply)), tools=[],
                         middleware=[middleware])
    return agent.invoke({"messages": [("user", TEXT)]})["messages"]


for strategy, kind in [("redact", "email"), ("mask", "credit_card"),
                       ("hash", "email")]:
    messages = seen_by_model(PIIMiddleware(kind, strategy=strategy))
    print(f"{strategy:6}->", messages[0].content)
# listing:end

# listing:start
reply = "Contact bob@example.org"
off = seen_by_model(PIIMiddleware("email", strategy="redact"), reply)
on = seen_by_model(
    PIIMiddleware("email", strategy="redact", apply_to_output=True), reply)
print("default      ->", off[-1].content)
print("apply_to_output ->", on[-1].content)
# listing:end
