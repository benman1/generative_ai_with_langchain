"""Build the chapter 10 notebooks from the listing scripts.

The l*.py files are the source. Run `python build_notebooks.py` after editing
one, then `--execute` to run every notebook and save its output. Do not edit
the notebooks by hand.
"""

import ast
import re
import sys
import textwrap
from pathlib import Path

import nbformat
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent

NOTEBOOKS = {
    "security_and_compliance.ipynb": (
        "Chapter 10, security and compliance",
        ["l01_indirect_injection", "l02_runaway_loop", "l17_tls_check",
         "l18_encrypted_checkpoints", "l21_attack_loop", "l24_erase_user",
         "l25_approval_record", "l26_trace_masking", "l27_store_ttl"]),
    "guardrails.ipynb": (
        "Chapter 10, guardrails",
        ["l03_content_filter", "l05_branch_and_callback", "l06_conditional_edge",
         "l08_pii", "l10_safety_guardrail", "l13_four_layers", "l14_typed_cascade",
         "l15_z3_rules", "l16_human_approval"]),
    "safety_model.ipynb": (
        "Chapter 10, a safety model as the checker (downloads about 1.2 GB)",
        ["l11_safety_model"]),
}


def body(path):
    """Docstring text and the code split into cells: one per printed block."""
    source = path.read_text()
    doc = ast.get_docstring(ast.parse(source)) or ""
    text = re.sub(r'^""".*?"""\n', "", source, count=1, flags=re.S)
    text = text.replace('if __name__ == "__main__":\n', "")
    chunks, current = [], []
    for line in text.splitlines():
        if line.strip() in ("# listing:start", "# listing:end"):
            chunks.append(current)
            current = []
        else:
            current.append(line)
    chunks.append(current)
    cells = [textwrap.dedent("\n".join(c)).strip("\n") + "\n" for c in chunks
             if any(line.strip() for line in c)]
    return doc, cells


def build(name, title, stems):
    nb = nbformat.v4.new_notebook()
    cells = [nbformat.v4.new_markdown_cell(
        f"# {title}\n\nGenerated from the listing scripts by `build_notebooks.py`. "
        "Run the cells in order from the `chapter10` folder.")]
    for stem in stems:
        doc, code_cells = body(HERE / f"{stem}.py")
        cells.append(nbformat.v4.new_markdown_cell(f"## {stem[:3].upper()}: {doc}"))
        cells.extend(nbformat.v4.new_code_cell(code) for code in code_cells)
    nb.cells = cells
    nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3",
                                 "language": "python"}
    return nb


if __name__ == "__main__":
    execute = "--execute" in sys.argv
    for name, (title, stems) in NOTEBOOKS.items():
        if name == "safety_model.ipynb" and execute:
            print("skipping execution of", name, "(needs the model)", flush=True)
        nb = build(name, title, stems)
        if execute and name != "safety_model.ipynb":
            NotebookClient(nb, timeout=300, resources={"metadata": {"path": str(HERE)}}
                           ).execute()
            print("executed", name, flush=True)
        nbformat.write(nb, HERE / name)
        print("wrote", name, flush=True)
