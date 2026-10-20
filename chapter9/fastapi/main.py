"""FastAPI chat service around a LangChain v1 agent, with per-thread memory and token streaming."""

import logging
import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langgraph.checkpoint.memory import InMemorySaver

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

SYSTEM_PROMPT = "You are a concise travel assistant."


def build_agent(model=None):
    """Create the agent. The checkpointer keeps one conversation per thread_id."""
    model = model or init_chat_model(
        os.environ.get("MODEL", "anthropic:claude-haiku-5-5"), temperature=0
    )
    return create_agent(model, system_prompt=SYSTEM_PROMPT, checkpointer=InMemorySaver())


def create_app(agent, ready_checks=()) -> FastAPI:
    """`ready_checks` are callables that raise when a dependency (a vector store) is down."""
    app = FastAPI()
    templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request):
        return templates.TemplateResponse(request, "index.html")

    @app.get("/health")
    async def health():
        """Liveness: the process is up. It never calls the model, so a probe costs nothing."""
        return {"status": "ok"}

    @app.get("/ready")
    async def ready():
        """Readiness: every dependency check passes. Cheap checks only, never a model call."""
        for check in ready_checks:
            try:
                check()
            except Exception as error:
                return JSONResponse(
                    status_code=503, content={"status": "unready", "error": str(error)}
                )
        return {"status": "ready"}

    @app.post("/chat")
    async def chat(request: Request):
        data = await request.json()
        message = data.get("message", "")
        if not message:
            return {"response": "No message provided"}
        config = {"configurable": {"thread_id": data.get("thread_id", "default")}}
        result = await agent.ainvoke({"messages": [("user", message)]}, config)
        return {"response": result["messages"][-1].text}

    @app.websocket("/ws")
    async def stream(websocket: WebSocket):
        await websocket.accept()
        config = {"configurable": {"thread_id": str(id(websocket))}}
        try:
            while True:
                message = (await websocket.receive_json()).get("message", "")
                if not message:
                    await websocket.send_json(
                        {
                            "sender": "bot",
                            "message_type": "error",
                            "message": "No message provided",
                        }
                    )
                    continue
                await websocket.send_json({"sender": "bot", "message_type": "start"})
                async for chunk, _ in agent.astream(
                    {"messages": [("user", message)]}, config, stream_mode="messages"
                ):
                    if chunk.text:
                        await websocket.send_json(
                            {"sender": "bot", "message_type": "stream", "message": chunk.text}
                        )
                await websocket.send_json({"sender": "bot", "message_type": "end"})
        except WebSocketDisconnect:
            logger.info("Client disconnected")

    return app


if __name__ == "__main__":
    uvicorn.run(create_app(build_agent()), host="127.0.0.1", port=8000)
