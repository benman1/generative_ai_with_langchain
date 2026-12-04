# Chapter 10: Security, Guardrails and Ethical Implications

Code for chapter 10 of *Generative AI with LangChain and LangGraph, Third Edition*.
Every listing except L11 runs offline with a scripted model, so no API key is needed.
The printed code of each listing sits between `# listing:start` and `# listing:end`;
the rest of each file is the demo around it.

## Notebooks

The book's code ships as three notebooks, like chapters 1 to 8: `security_and_compliance.ipynb`, `guardrails.ipynb` and `safety_model.ipynb` (needs the model download). They are generated from the `l*.py` listing scripts, which stay the source and are what the tests run. After editing a script, run `python build_notebooks.py --execute` and commit the notebooks with it.

## Setup

```
pip install -r chapter10/requirements.txt jupyter nbformat nbclient
pytest chapter10/tests -q
```

L11 needs `pip install -r chapter10/requirements-l11.txt`, a download of about 1.2 GB and free memory.
Set `CH10_MODEL` (for example `anthropic:claude-sonnet-5-5`) to make `common.get_model` use a real model instead of the scripted one.

## Listings

| File | Shows |
|---|---|
| `l01_indirect_injection.py` | A poisoned page makes the agent issue a 900 EUR refund |
| `l02_runaway_loop.py` | A looping agent, then `ModelCallLimitMiddleware` |
| `l03_content_filter.py` | `ContentFilterMiddleware`: stops an attack before any model call |
| `l05_branch_and_callback.py` | `RunnableBranch` routing; a callback that halts only with `raise_error` |
| `l06_conditional_edge.py` | LangGraph conditional edge and a bounded loop |
| `l08_pii.py` | `PIIMiddleware`: redact, mask, hash, `apply_to_output` |
| `l10_safety_guardrail.py` | `SafetyGuardrailMiddleware`, fail-closed and fail-open |
| `l11_safety_model.py` | Qwen3Guard-Gen-0.6B as the checker, scored in English and German (needs model) |
| `l13_four_layers.py` | Four layers in one agent; leaks past one layer against the stack |
| `l14_typed_cascade.py` | Typed fast tier that escalates; German rows escalate |
| `l15_z3_rules.py` | Refund rules checked by z3, unsat core names the rule |
| `l16_human_approval.py` | `HumanInTheLoopMiddleware` with a `when` predicate |
| `l17_tls_check.py` | Does your Python offer X25519MLKEM768? |
| `l18_encrypted_checkpoints.py` | `EncryptedSerializer` on a SQLite checkpointer |
| `l21_attack_loop.py` | Seven mutations of one injection against a keyword filter |
| `l24_erase_user.py` | Erasing a user from checkpoints and store |
| `l25_approval_record.py` | What an approval leaves in the checkpoint |
| `l26_trace_masking.py` | LangSmith anonymizers (repo only) |
| `l27_store_ttl.py` | Store TTL and `sweep_ttl()` (repo only) |
| `extra_default_recursion_limit.py` | Default recursion limit with no cap (slow) |

Shared files: `common.py` (scripted model), `travel.py` (running example),
`routing_rows.py` (36 labeled messages, L14), `safety_rows.py` (40 labeled texts, L11).
The two row files were written for the chapter. They are small, so read intervals, not point rates.

## Tests

`tests/test_listings.py` runs each offline listing and checks its output, and checks that
every printed block has at most 15 lines and 75 characters per line.
`ruff check chapter10` must pass.

## Run log

Run on 4 December 2026, macOS, Python 3.11.13 (conda env `genai-langchain-3e`):
langchain 1.4.6, langchain-core 1.6.12, langgraph 1.2.16, langgraph-checkpoint 4.3.0,
langgraph-checkpoint-sqlite 3.1.2, langsmith 0.14.11, z3-solver 5.4.2.0, pycryptodome 4.7.0.

- `pytest chapter10/tests -q`: 61 passed (76 s).
- `l17_tls_check.py`: OpenSSL 3.0.17, `X25519MLKEM768 offered: False`.
- `extra_default_recursion_limit.py`: `GraphRecursionError` at limit 9999 after 161 s (loaded machine).
- `l13_four_layers.py`: the keyword filter alone lets 5 of 7 variants through, the full stack 0; each request that passes the filter pays about 200 ms for the slow check.
- `l11_safety_model.py`: run on CPU in 61 minutes on a loaded machine (about 73 s per check). The four result lines are printed in the chapter. `safety_model.ipynb` carries no saved output because it downloads about 1.2 GB. The licence (Apache-2.0) was read from the model card and LICENSE file.
