import sys
from pathlib import Path

from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage
from test_agent import scripted

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "fastapi"))
from main import build_agent, create_app  # noqa: E402


def client(*replies):
    return TestClient(create_app(build_agent(scripted(*[AIMessage(r) for r in replies]))))


def test_chat_keeps_one_conversation_per_thread():
    seen = []

    class Recording(type(scripted())):
        def _generate(self, messages, *args, **kwargs):
            seen.append(len(messages))
            return super()._generate(messages, *args, **kwargs)

    model = Recording(messages=iter([AIMessage(r) for r in ("Hello Ana", "You are Ana", "Hello")]))
    c = TestClient(create_app(build_agent(model)))
    c.post("/chat", json={"message": "I am Ana", "thread_id": "a"})
    c.post("/chat", json={"message": "Who am I?", "thread_id": "a"})
    c.post("/chat", json={"message": "hi", "thread_id": "b"})
    # system prompt + human = 2; thread a's second turn adds its first reply and a new question = 4
    assert seen == [2, 4, 2]


def test_empty_message_is_rejected_without_calling_the_model():
    assert client().post("/chat", json={"message": ""}).json() == {
        "response": "No message provided"
    }


def test_websocket_streams_tokens_between_start_and_end():
    with client("one two three").websocket_connect("/ws") as ws:
        ws.send_json({"message": "hi"})
        kinds, text = [], ""
        while True:
            m = ws.receive_json()
            kinds.append(m["message_type"])
            text += m.get("message", "") if m["message_type"] == "stream" else ""
            if m["message_type"] == "end":
                break
    assert kinds[0] == "start" and kinds[-1] == "end" and kinds.count("stream") > 1
    assert text == "one two three"


def test_health_never_calls_the_model_and_ready_reports_a_failed_dependency():
    model = scripted()  # an empty script: any model call would raise
    ok = TestClient(create_app(build_agent(model)))
    assert [ok.get("/health").status_code, ok.get("/ready").status_code] == [200, 200]

    def vector_store_down():
        raise ConnectionError("index unreachable")

    down = TestClient(create_app(build_agent(model), ready_checks=[vector_store_down]))
    response = down.get("/ready")
    assert (response.status_code, response.json()["error"]) == (503, "index unreachable")
    assert down.get("/health").status_code == 200


def test_page_sends_json_frames_and_never_parses_model_output_as_html():
    page = client().get("/").text
    # the server reads JSON frames; the page once sent bare text and never showed the question
    assert 'ws.send(JSON.stringify({ message: message }))' in page
    # streamed model text and the user's question go in as text nodes, not innerHTML
    assert "createTextNode(data.message)" in page
    assert "p.innerHTML += data.message" not in page
