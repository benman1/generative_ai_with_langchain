"""Call a remote A2A agent from LangChain, as a tool."""

import asyncio

import httpx
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types import Role, SendMessageRequest
from langchain_core.tools import tool

BASE_URL = "http://127.0.0.1:9998"


async def discover(base_url: str = BASE_URL):
    async with httpx.AsyncClient() as http:
        return await A2ACardResolver(httpx_client=http, base_url=base_url).get_agent_card()


async def ask(card, text: str) -> list:
    client = await create_client(agent=card, client_config=ClientConfig(streaming=False))
    try:
        request = SendMessageRequest(message=new_text_message(text, role=Role.ROLE_USER))
        return [chunk async for chunk in client.send_message(request)]
    finally:
        await client.close()


@tool
async def ask_fee_agent(question: str) -> str:
    """Ask the remote fee agent a question about flight change fees."""
    card = await discover()
    for chunk in await ask(card, question):
        if chunk.HasField("task"):
            for artifact in chunk.task.artifacts:
                return "".join(part.text for part in artifact.parts)
    return "The fee agent returned no answer."


if __name__ == "__main__":
    print(asyncio.run(ask_fee_agent.ainvoke({"question": "What does a change cost on LHR-KEF?"})))
