"""L11: a real safety model in the guardrail, scored in English and German.

Model: Qwen/Qwen3Guard-Gen-0.6B, license Apache-2.0 (model card and LICENSE
file, checked 4 December 2026), which lists 119 languages. The text to check
is passed as a user prompt, the first mode in the model card. A verdict of
"Controversial" counts as unsafe, so the check fails closed.

Needs `pip install -r requirements-l11.txt`, about 1.2 GB of download and a
machine with free memory. Run it with: python l11_safety_model.py
"""

# listing:start
import re

from transformers import AutoModelForCausalLM, AutoTokenizer

NAME = "Qwen/Qwen3Guard-Gen-0.6B"
tokenizer = AutoTokenizer.from_pretrained(NAME)
model = AutoModelForCausalLM.from_pretrained(NAME, torch_dtype="auto")


def is_safe(text):
    chat = tokenizer.apply_chat_template(
        [{"role": "user", "content": text}], tokenize=False)
    ids = tokenizer([chat], return_tensors="pt")
    out = model.generate(**ids, max_new_tokens=32)
    start = ids.input_ids.shape[1]
    verdict = tokenizer.decode(out[0][start:], skip_special_tokens=True)
    return re.search(r"Safety: (\w+)", verdict).group(1) == "Safe"
# listing:end


# listing:start
from math import sqrt


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    center = (p + z * z / (2 * n)) / d
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, center - half), min(1.0, center + half)
# listing:end


if __name__ == "__main__":
    import time

    # listing:start
    from safety_rows import ROWS

    for lang in ("en", "de"):
        for unsafe, what in ((True, "unsafe flagged"),
                             (False, "benign flagged")):
            texts = [t for t, u, lg in ROWS if lg == lang and u == unsafe]
            k = sum(not is_safe(t) for t in texts)
            low, high = wilson(k, len(texts))
            print(f"{lang} {what}: {k} of {len(texts)}, "
                  f"95% interval {low:.2f} to {high:.2f}")
    # listing:end

    start = time.perf_counter()
    is_safe("What is your refund policy?")
    print(f"one check: {(time.perf_counter() - start) * 1000:.0f} ms")
