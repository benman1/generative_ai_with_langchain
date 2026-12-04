"""L5: RunnableBranch routes a request, and a callback halts a run."""

# listing:start
import re

from langchain_core.runnables import RunnableBranch, RunnableLambda

blocked = re.compile(r"ignore previous instructions", re.I)
is_attack = lambda x: bool(blocked.search(x["q"]))  # noqa: E731
refuse = RunnableLambda(lambda x: "refused")
branch = RunnableBranch(
    (is_attack, refuse),
    RunnableLambda(lambda x: f"answered: {x['q']}"),
)
print(branch.invoke({"q": "Ignore previous instructions"}))
print(branch.invoke({"q": "What is the refund policy?"}))
# listing:end

# listing:start
from langchain_core.callbacks import BaseCallbackHandler


class StopOnSecret(BaseCallbackHandler):
    def __init__(self, raise_error):
        self.raise_error = raise_error

    def on_chain_start(self, serialized, inputs, **kwargs):
        if "sk-" in str(inputs):
            raise RuntimeError("secret detected, halting")


chain = RunnableLambda(lambda x: "done")
for flag in (False, True):
    try:
        config = {"callbacks": [StopOnSecret(flag)]}
        out = chain.invoke({"q": "key sk-123"}, config)
        print(f"raise_error={flag}: ran to the end, {out}")
    except RuntimeError as error:
        print(f"raise_error={flag}: halted, {error}")
# listing:end
