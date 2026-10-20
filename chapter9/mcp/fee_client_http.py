import asyncio
import os

from langchain_mcp_adapters.client import MultiServerMCPClient


def connection(token: str | None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return {
        "fees": {
            "transport": "streamable_http",
            "url": "http://127.0.0.1:8100/mcp",
            "headers": headers,
        }
    }


async def main():
    for label, token in [("no token", None), ("right token", os.environ["FEE_SERVER_TOKEN"])]:
        try:
            tools = await MultiServerMCPClient(connection(token)).get_tools()
            print(label, "->", [t.name for t in tools])
        except Exception as error:
            print(label, "->", type(error).__name__)


if __name__ == "__main__":
    asyncio.run(main())
