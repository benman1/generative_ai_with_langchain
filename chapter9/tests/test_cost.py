import sys
from pathlib import Path

from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
from langchain_core.messages import AIMessage

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cost import estimate_cost, make_cascade, tracked_invoke  # noqa: E402


def chat(*texts):
    return GenericFakeChatModel(messages=iter([AIMessage(t) for t in texts]))


def test_relevant_cheap_answer_is_kept_and_the_strong_model_is_not_called():
    strong = chat("never used")
    answer = make_cascade(chat("40 GBP."), strong, chat("It answers the question.\nY"))
    assert answer("What is the change fee?").content == "40 GBP."
    assert next(iter(strong.messages), None) is not None


def test_irrelevant_cheap_answer_escalates():
    answer = make_cascade(chat("Bananas."), chat("40 GBP, from the fare rules."), chat("No.\nN"))
    assert answer("What is the change fee?").content == "40 GBP, from the fare rules."


def test_usage_is_grouped_by_model_and_priced():
    reply = AIMessage(
        "hi",
        usage_metadata={"input_tokens": 1000, "output_tokens": 200, "total_tokens": 1200},
        response_metadata={"model_name": "small"},
    )
    _, usage = tracked_invoke(chat_with(reply), "hello")
    assert usage == {"small": {"input_tokens": 1000, "output_tokens": 200, "total_tokens": 1200}}
    # illustrative prices: 1 and 5 per million tokens
    assert estimate_cost(usage, {"small": (1.0, 5.0)}) == 0.002


def chat_with(message):
    return GenericFakeChatModel(messages=iter([message]))
