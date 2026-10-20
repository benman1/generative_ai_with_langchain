"""Input and output guards for a LangChain v1 agent, written as middleware."""

import re
from collections.abc import Callable

from langchain.agents import create_agent
from langchain.agents.middleware import PIIMiddleware, after_model, before_model
from langchain_core.messages import AIMessage, ToolMessage

REFUSAL = "I can't help with that request. A human agent can pick this up."


def make_injection_guard(classify: Callable[[str], tuple[str, float]], threshold: float = 0.7):
    """Block a turn before the model sees it if `classify` calls the text an injection.

    `classify` returns (label, score), so a Hugging Face pipeline, a hosted guard or a
    test double plugs in the same way.
    """

    @before_model(can_jump_to=["end"])
    def injection_guard(state, runtime):
        last = state["messages"][-1]
        if last.type != "human":
            return None
        label, score = classify(last.content)
        if label == "INJECTION" and score > threshold:
            return {"messages": [AIMessage(REFUSAL)], "jump_to": "end"}
        return None

    return injection_guard


WITHHELD = "[Tool result withheld: it contained instructions addressed to the assistant.]"


def make_tool_result_guard(classify: Callable[[str], tuple[str, float]], threshold: float = 0.7):
    """Replace a tool result that looks like an injection before the model reads it.

    Retrieved passages and API responses are text the user never typed, so the input guard
    never sees them. The replacement reuses the message id, which swaps it in place.
    """

    @before_model
    def tool_result_guard(state, runtime):
        replaced = []
        for message in reversed(state["messages"]):
            if not isinstance(message, ToolMessage):
                break
            label, score = classify(str(message.content))
            if label == "INJECTION" and score > threshold:
                replaced.append(
                    ToolMessage(WITHHELD, tool_call_id=message.tool_call_id, id=message.id)
                )
        return {"messages": replaced} if replaced else None

    return tool_result_guard


DEFINITIVE_ADVICE = re.compile(
    r"\byou (do not|don't) need a visa\b|\byou are (cleared|allowed) to (enter|travel)\b", re.I
)


@after_model
def advice_guard(state, runtime):
    """Replace an answer that states a visa or entry rule as settled fact.

    A returned message is appended to the history. Reusing the original id replaces it.
    """
    last = state["messages"][-1]
    if isinstance(last, AIMessage) and not last.tool_calls and DEFINITIVE_ADVICE.search(last.text):
        return {
            "messages": [
                AIMessage(
                    "Entry rules change. Please confirm with the embassy or airline.", id=last.id
                )
            ]
        }
    return None


pii_guards = [
    PIIMiddleware("email", strategy="redact"),
    PIIMiddleware("credit_card", strategy="block"),
]


TAG_BLOCK = re.compile("[\U000e0000-\U000e007f]")


def reveal_hidden_text(text: str) -> str:
    """Append text hidden in Unicode tag characters as plain ASCII.

    Tag characters are invisible on screen, a classifier tends to read them as nothing, and
    a model may still read them as the instruction they spell.
    """
    hidden = "".join(chr(ord(c) - 0xE0000) for c in text if 0xE0020 <= ord(c) <= 0xE007E)
    return f"{TAG_BLOCK.sub('', text)} {hidden}".strip()


def build_guarded_agent(model, tools, classify):
    """Guards in the order the checks run: personal data, input, tool results, answer."""
    return create_agent(
        model,
        tools=tools,
        middleware=[
            PIIMiddleware("email", strategy="redact"),
            make_injection_guard(classify),
            make_tool_result_guard(classify),
            advice_guard,
        ],
    )
