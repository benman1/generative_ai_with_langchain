import asyncio
import sys
from pathlib import Path

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient

SERVER = str(Path(__file__).with_name("fee_server.py"))


async def build_agent(model):
    client = MultiServerMCPClient(
        {"fees": {"command": sys.executable, "args": [SERVER], "transport": "stdio"}}
    )
    tools = await client.get_tools()
    return create_agent(model, tools=tools)


if __name__ == "__main__":
    from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
    from langchain_core.messages import AIMessage

    class Scripted(GenericFakeChatModel):
        def bind_tools(self, tools, **kw):
            return self

    async def main():
        model = Scripted(
            messages=iter(
                [
                    AIMessage(
                        "",
                        tool_calls=[
                            {"name": "change_fee", "args": {"route": "LHR-KEF"}, "id": "1"}
                        ],
                    ),
                    AIMessage("40 GBP."),
                ]
            )
        )
        agent = await build_agent(model)
        out = await agent.ainvoke({"messages": [("user", "Change fee LHR-KEF?")]})
        for m in out["messages"]:
            print(m.type, repr(m.content))

    asyncio.run(main())
