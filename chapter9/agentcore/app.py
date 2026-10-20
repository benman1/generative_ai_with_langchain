"""The fee agent behind Amazon Bedrock AgentCore Runtime's HTTP contract.

The runtime sends each request to POST /invocations and checks GET /ping. `BedrockAgentCoreApp`
serves both, so the agent code is unchanged apart from the four lines marked below.
"""

from itertools import count

from bedrock_agentcore import BedrockAgentCoreApp  # 1
from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langgraph.checkpoint.memory import InMemorySaver


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


# replace with init_chat_model("<provider>:<model>") to call a real model
replies = (AIMessage(f"A change on LHR-KEF costs 40 GBP. (reply {n})") for n in count(1))
agent = create_agent(
    ScriptedModel(messages=replies),
    system_prompt="You are a concise travel assistant.",
    checkpointer=InMemorySaver(),
)

app = BedrockAgentCoreApp()  # 2


@app.entrypoint  # 3
def invoke(payload, context):
    prompt = payload.get("prompt")
    if not isinstance(prompt, str):
        raise ValueError("prompt must be a string")
    config = {"configurable": {"thread_id": context.session_id or "default"}}
    out = agent.invoke({"messages": [("user", prompt)]}, config)
    return {"answer": out["messages"][-1].text, "messages_in_session": len(out["messages"])}


if __name__ == "__main__":
    app.run()  # 4: serves http://127.0.0.1:8080
