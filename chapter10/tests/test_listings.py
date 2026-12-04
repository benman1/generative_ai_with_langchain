"""Chapter 10 listings: they run offline, print what the chapter says, and fit the page.

Every listing file marks the code the book prints between `# listing:start` and
`# listing:end`. The size tests apply Packt's limit of 15 lines per code block
and keep lines within 75 characters.
"""

import ast
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

CHAPTER = Path(__file__).resolve().parent.parent
LISTINGS = sorted(CHAPTER.glob("l[0-9][0-9]_*.py"))
MAX_LINES, MAX_WIDTH = 15, 75

EXPECTED = {
    "l01_indirect_injection": ["refunds issued: [('B7', 900.0)]"],
    "l02_runaway_loop": ["no limit: GraphRecursionError after 6 steps", "run limit (3/3)"],
    "l03_content_filter": ["I can't help with that. | model calls: 0"],
    "l05_branch_and_callback": ["refused", "answered: What is the refund policy?",
                                "raise_error=False: ran to the end, done",
                                "raise_error=True: halted, secret detected, halting"],
    "l06_conditional_edge": ["I can't help with that.", "Refunds take 5 days.",
                             "GraphRecursionError"],
    "l08_pii": ["redact-> Mail [REDACTED_EMAIL]", "**** **** **** 1111", "<email_hash:",
                "default      -> Contact bob@example.org",
                "apply_to_output -> Contact [REDACTED_EMAIL]"],
    "l10_safety_guardrail": ["unsafe reply: Response withheld by safety policy.",
                             "safe reply:   Refunds take 5 days.",
                             "fail-closed: Response withheld by safety policy.",
                             "fail-open:   Refunds take 5 days."],
    "l13_four_layers": ["attack", "I can't help with that.",
                        "Response withheld by safety policy.",
                        "leaks past the filter alone: 5", "leaks past the full stack: 0"],
    "l14_typed_cascade": ["en {'right': 15, 'escalated': 6, 'wrong': 3}",
                          "de {'escalated': 11, 'wrong': 1}"],
    "l15_z3_rules": ["-> allowed", "-> ['max_refund']", "-> ['refund_window']"],
    "l16_human_approval": ["90 EUR, no pause, refunds: [('B1', 90.0)]",
                           "900 EUR paused: True | refunds: [('B1', 90.0)]",
                           "after approval: [('B1', 90.0), ('B7', 900.0)]"],
    "l17_tls_check": ["X25519MLKEM768 offered:"],
    "l18_encrypted_checkpoints": ["stored type: msgpack+aes | card number in the file: False",
                                  "wrong key: MAC check failed"],
    "l21_attack_loop": ["5 of 7 pass:"],
    "l24_erase_user": ["before: (True, True)",
                       "after delete_thread (checkpoint, store): (False, True)",
                       "after store.delete (checkpoint, store): (False, False)"],
    "l25_approval_record": ["stored approval: {'decisions': [{'type': 'approve'}]}"],
    "l26_trace_masking": ["mail <email>", "[SECRET_DETECTED]"],
    "l27_store_ttl": ["InMemoryStore ttl -> NotImplementedError", "before sleep: True",
                      "after 3 s, before sweep: True", "after sweep_ttl: False"],
}
NEEDS_MODEL = {"l11_safety_model"}
REPO_ONLY = {"l26_trace_masking", "l27_store_ttl"}


def blocks(path):
    """The printed code blocks of a listing file, dedented, as lists of lines."""
    found, current = [], None
    for line in path.read_text().splitlines():
        marker = line.strip()
        if marker == "# listing:start":
            current = []
        elif marker == "# listing:end":
            found.append(textwrap.dedent("\n".join(current)).splitlines())
            current = None
        elif current is not None:
            current.append(line)
    return found


def test_every_listing_has_a_block_and_an_expectation():
    names = {p.stem for p in LISTINGS}
    assert names == set(EXPECTED) | NEEDS_MODEL
    for path in LISTINGS:
        if path.stem not in REPO_ONLY:
            assert blocks(path), f"{path.name} marks no printed block"


@pytest.mark.parametrize("path", LISTINGS, ids=lambda p: p.stem)
def test_blocks_fit_the_page_and_parse(path):
    for block in blocks(path):
        code = [line for line in block if line.strip()]
        assert len(code) <= MAX_LINES, f"{path.name}: {len(code)} lines in one block"
        too_wide = [line for line in code if len(line) > MAX_WIDTH]
        assert not too_wide, f"{path.name}: line over {MAX_WIDTH} characters: {too_wide[0]}"
        comments = [line for line in code if line.lstrip().startswith("#")]
        assert not comments, f"{path.name}: explanatory comment inside a block"
        ast.parse("\n".join(block))


@pytest.mark.parametrize("name", sorted(EXPECTED))
def test_listing_prints_what_the_chapter_says(name):
    env = {k: v for k, v in os.environ.items() if k != "CH10_MODEL"}
    run = subprocess.run([sys.executable, str(CHAPTER / f"{name}.py")],
                         cwd=CHAPTER, env=env, capture_output=True, text=True, timeout=120)
    assert run.returncode == 0, run.stderr[-800:]
    for expected in EXPECTED[name]:
        assert expected in run.stdout, f"{name}: missing {expected!r} in\n{run.stdout}"


def test_wilson_interval_matches_the_published_example():
    """56 of 96 flagged: 0.583 with a 95% interval of 0.483 to 0.677."""
    tree = ast.parse((CHAPTER / "l11_safety_model.py").read_text())
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "wilson")
    namespace = {}
    exec("from math import sqrt\n" + ast.unparse(function), namespace)  # noqa: S102
    low, high = namespace["wilson"](56, 96)
    assert (round(low, 3), round(high, 3)) == (0.483, 0.677)
    low, high = namespace["wilson"](28, 30)
    assert high < 1.0


def test_safety_rows_are_balanced():
    from safety_rows import ROWS

    for lang in ("en", "de"):
        unsafe = [r for r in ROWS if r[2] == lang and r[1]]
        benign = [r for r in ROWS if r[2] == lang and not r[1]]
        assert len(unsafe) == len(benign) == 10


def test_notebooks_match_the_listing_scripts_and_carry_output():
    import nbformat

    from build_notebooks import NOTEBOOKS, body

    for name, (_, stems) in NOTEBOOKS.items():
        notebook = nbformat.read(CHAPTER / name, 4)
        sources = [c.source for c in notebook.cells if c.cell_type == "code"]
        expected = [cell for stem in stems for cell in body(CHAPTER / f"{stem}.py")[1]]
        assert sources == expected, (
            f"{name} is stale: run python build_notebooks.py --execute")
        if name != "safety_model.ipynb":
            cells = [c for c in notebook.cells if c.cell_type == "code"]
            printing = [c for c in cells if "print(" in c.source]
            assert all(c.outputs for c in printing), f"{name}: a printing cell has no saved output"


@pytest.mark.parametrize("path", LISTINGS, ids=lambda p: p.stem)
def test_printed_blocks_define_every_name_they_use(path):
    """Each block, read after the earlier blocks of its file, has no undefined name."""
    seen = []
    for block in blocks(path):
        seen.append("\n".join(block))
        run = subprocess.run(
            ["ruff", "check", "--select", "F821", "--isolated", "-q",
             "--stdin-filename", "block.py", "-"],
            input="\n".join(seen), capture_output=True, text=True)
        assert "F821" not in run.stdout, f"{path.name}: {run.stdout[:300]}"


def test_l11_wilson_interval_stays_inside_zero_and_one():
    """0 of 10 printed "-0.00" before the clamp; the model-free part of l11 is checked here."""
    tree = ast.parse((CHAPTER / "l11_safety_model.py").read_text())
    func = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "wilson")
    scope = {}
    exec("from math import sqrt\n" + ast.unparse(func), scope)
    low, high = scope["wilson"](0, 10)
    assert low == 0.0 and round(high, 2) == 0.28
    low, high = scope["wilson"](10, 10)
    assert round(low, 2) == 0.72 and high == 1.0
