"""Start runs on a local `langgraph dev` server (port 2024) and read the thread back."""

import asyncio

from langgraph_sdk import get_client


async def main():
    client = get_client(url="http://127.0.0.1:2024")
    thread = await client.threads.create()
    for question in ["What does a change cost?", "And for a second passenger?"]:
        run = await client.runs.create(
            thread["thread_id"],
            "fees",
            input={"messages": [{"role": "user", "content": question}]},
        )
        print("status at creation:", run["status"])
        await client.runs.join(thread["thread_id"], run["run_id"])
        state = await client.threads.get_state(thread["thread_id"])
        print("messages in thread:", len(state["values"]["messages"]))


if __name__ == "__main__":
    asyncio.run(main())
