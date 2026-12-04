"""L14: a typed cascade. A fast tier decides when sure and escalates when not.

The data is our own small labeled set (routing_rows.py), not a benchmark. The
slow tier is a human queue, so an escalated message costs time and never
produces a wrong route.
"""

# listing:start
from typing import Literal

from pydantic import BaseModel

WORDS = {"refund": ("refund", "money back"),
         "booking": ("book", "reserve")}


class Route(BaseModel):
    label: Literal["refund", "booking", "other", "escalate"]


def fast_tier(text):
    hits = [label for label, words in WORDS.items()
            if any(word in text.lower() for word in words)]
    return Route(label=hits[0] if len(hits) == 1 else "escalate")
# listing:end


if __name__ == "__main__":
    # listing:start
    from collections import Counter

    from routing_rows import ROWS

    for language in ("en", "de"):
        tally = Counter()
        for text, truth, lang in ROWS:
            if lang == language:
                label = fast_tier(text).label
                tally["escalated" if label == "escalate"
                      else "right" if label == truth else "wrong"] += 1
        print(language, dict(tally))
    # listing:end
