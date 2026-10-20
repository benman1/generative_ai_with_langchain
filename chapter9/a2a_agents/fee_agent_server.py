"""Expose a LangChain agent as an A2A server."""

import uvicorn
from a2a.helpers import (
    get_message_text,
    new_task_from_user_message,
    new_text_message,
    new_text_part,
)
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill, TaskState
from langchain.agents import create_agent
from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from starlette.applications import Starlette

URL = "http://127.0.0.1:9998"


@tool
def change_fee(route: str) -> str:
    """Return the flight change fee for a route such as LHR-KEF."""
    return {"LHR-KEF": "40 GBP", "LHR-NRT": "65 GBP"}.get(route, "unknown route")


class ScriptedModel(GenericFakeChatModel):
    def bind_tools(self, tools, **kwargs):
        return self


def build_agent():
    """Offline stand-in. Replace the model with init_chat_model("anthropic:claude-haiku-5-5")."""
    model = ScriptedModel(
        messages=iter(
            [
                AIMessage(
                    "",
                    tool_calls=[{"name": "change_fee", "args": {"route": "LHR-KEF"}, "id": "c1"}],
                ),
                AIMessage("Changing a LHR-KEF booking costs 40 GBP."),
            ]
        )
    )
    return create_agent(model, tools=[change_fee])


class FeeAgentExecutor(AgentExecutor):
    def __init__(self, agent):
        self.agent = agent

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        task = context.current_task or new_task_from_user_message(context.message)
        if not context.current_task:
            await event_queue.enqueue_event(task)
        updater = TaskUpdater(event_queue=event_queue, task_id=task.id, context_id=task.context_id)
        await updater.update_status(TaskState.TASK_STATE_WORKING, new_text_message("Working"))
        out = await self.agent.ainvoke({"messages": [("user", get_message_text(context.message))]})
        await updater.add_artifact(
            parts=[new_text_part(text=out["messages"][-1].text, media_type="text/plain")]
        )
        await updater.update_status(TaskState.TASK_STATE_COMPLETED, new_text_message("Done"))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise NotImplementedError("cancel is not supported")


card = AgentCard(
    name="Fee Agent",
    description="Answers questions about flight change fees.",
    version="0.1.0",
    default_input_modes=["text/plain"],
    default_output_modes=["text/plain"],
    capabilities=AgentCapabilities(streaming=True),
    supported_interfaces=[
        AgentInterface(protocol_binding="JSONRPC", url=URL, protocol_version="1.0")
    ],
    skills=[
        AgentSkill(
            id="change_fee",
            name="Change fees",
            description="Look up the change fee for a route.",
            tags=["fees"],
            examples=["What does a change cost on LHR-KEF?"],
        )
    ],
)


def make_app():
    handler = DefaultRequestHandler(
        agent_executor=FeeAgentExecutor(build_agent()),
        task_store=InMemoryTaskStore(),
        agent_card=card,
    )
    routes = [*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")]
    return Starlette(routes=routes)


if __name__ == "__main__":
    uvicorn.run(make_app(), host="127.0.0.1", port=9998)
