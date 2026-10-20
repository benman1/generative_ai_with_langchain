"""Cost control: a two-model cascade and per-model token accounting."""

from langchain_classic.evaluation import load_evaluator
from langchain_core.callbacks import UsageMetadataCallbackHandler


def make_cascade(cheap, strong, judge):
    """Answer with `cheap`; escalate to `strong` if `judge` says the answer misses the question."""
    evaluator = load_evaluator("criteria", criteria="relevance", llm=judge)

    def answer(query: str):
        draft = cheap.invoke(query)
        verdict = evaluator.evaluate_strings(prediction=draft.text, input=query)
        # the criteria evaluator scores 1 (criterion met) or 0, not a 1-5 scale
        return draft if verdict["score"] == 1 else strong.invoke(query)

    return answer


def estimate_cost(usage_by_model: dict, prices_per_million: dict) -> float:
    """USD for the tokens in a UsageMetadataCallbackHandler, given (input, output) prices."""
    total = 0.0
    for model, usage in usage_by_model.items():
        price_in, price_out = prices_per_million[model]
        total += (usage["input_tokens"] * price_in + usage["output_tokens"] * price_out) / 1e6
    return total


def tracked_invoke(model, prompt: str):
    """Invoke `model` and return the reply with the tokens it used, grouped by model name."""
    handler = UsageMetadataCallbackHandler()
    reply = model.invoke(prompt, config={"callbacks": [handler]})
    return reply, handler.usage_metadata
