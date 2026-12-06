"""Execute the bilingual teaching notebooks and generate shared site assets."""

import json
import re
from pathlib import Path
from shutil import copy2
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
LESSONS = {
    "qrda": "audio",
    "frqa": "audio",
    "qrds": "audio",
    "qrma": "audio",
    "frqi": "image",
    "neqr": "image",
}


def metrics_table(metrics, language):
    labels = [
        ("qubits", "Data qubits", "کیوبیت داده"),
        ("shots", "Shots", "اندازه‌گیری"),
        ("state_fidelity", "Independent state fidelity", "وفاداری حالت مستقل"),
        ("measurement_tvd", "Measurement TVD", "فاصله تغییر کل"),
        ("mae", "MAE (sample units)", "MAE (واحد نمونه)"),
        ("mse", "MSE (squared units)", "MSE (مجذور واحد)"),
        ("logical_depth", "Logical depth", "عمق منطقی"),
        ("logical_size", "Logical size", "تعداد عملیات منطقی"),
        ("transpiled_depth", "Transpiled depth", "عمق تجزیه‌شده"),
        ("transpiled_size", "Transpiled size", "تعداد عملیات تجزیه‌شده"),
        ("cx", "Transpiled CX", "گیت CX"),
    ]
    header = "| Metric | Value |" if language == "en" else "| معیار | مقدار |"
    rows = [header, "|---|---:|"]
    for key, en, fa in labels:
        value = metrics[key]
        formatted = f"{value:.8g}" if isinstance(value, float) else str(value)
        label = en if language == "en" else fa
        rows.append(f"| {label} | {formatted} |")
    return "\n".join(rows)


def build_fundamentals_notebooks():
    """Execute every chapter example and publish a shared downloadable notebook."""
    pattern = re.compile(r"^```python[ \t]*\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
    english = ROOT / "learning" / "en" / "fundamentals"
    persian = ROOT / "learning" / "fa" / "fundamentals"
    chapters = sorted(english.glob("[0-9][0-9].md"))
    if not chapters or [p.name for p in chapters] != [
        p.name for p in sorted(persian.glob("[0-9][0-9].md"))
    ]:
        raise RuntimeError("Fundamentals chapter parity failed")
    for chapter in chapters:
        en = chapter.read_text(encoding="utf-8")
        fa = (persian / chapter.name).read_text(encoding="utf-8")
        examples = pattern.findall(en)
        if not examples or examples != pattern.findall(fa):
            raise RuntimeError(f"Fundamentals example parity failed: {chapter.name}")
        title = en.splitlines()[0]
        title_fa = fa.splitlines()[0]
        notebook = nbformat.v4.new_notebook(
            metadata={
                "kernelspec": {
                    "display_name": "Python 3",
                    "language": "python",
                    "name": "python3",
                }
            },
            cells=[
                nbformat.v4.new_markdown_cell(
                    f"{title}\n\n{title_fa}\n\n"
                    "Run the examples with the repository's teaching environment. "
                    "Assertions compare outputs with mathematical expectations. "
                    "These are analytical or simulated results, not hardware measurements."
                )
            ],
        )
        for index, example in enumerate(examples, 1):
            notebook.cells.append(nbformat.v4.new_markdown_cell(f"## Example {index}"))
            notebook.cells.append(nbformat.v4.new_code_cell(example.rstrip()))
        with TemporaryDirectory() as work:
            notebook = NotebookClient(
                notebook,
                timeout=180,
                kernel_name="python3",
                resources={"metadata": {"path": work}},
            ).execute()
        for folder in (english, persian):
            target = folder / "assets" / "notebooks"
            target.mkdir(parents=True, exist_ok=True)
            nbformat.write(notebook, target / f"{chapter.stem}.ipynb")
        print(f"Executed fundamentals notebook {chapter.stem}: {len(examples)} examples")


def main():
    build_fundamentals_notebooks()
    for slug, folder in LESSONS.items():
        source = ROOT / "notebooks" / "learning" / f"{slug}.ipynb"
        notebook = nbformat.read(source, as_version=4)
        code = notebook.cells[2].source.strip()
        for language in ("en", "fa"):
            chapter = ROOT / "learning" / language / folder / f"{slug}.md"
            if f"```python\n{code}\n```" not in chapter.read_text(encoding="utf-8"):
                raise RuntimeError(f"Code mismatch: {chapter}")
        with TemporaryDirectory() as work:
            notebook = NotebookClient(
                notebook,
                timeout=180,
                kernel_name="python3",
                resources={"metadata": {"path": work}},
            ).execute()
            assets = Path(work) / "artifacts"
            executed = Path(work) / "executed.ipynb"
            nbformat.write(notebook, executed)
            for language in ("en", "fa"):
                target = ROOT / "learning" / language / "assets" / "lessons" / slug
                target.mkdir(parents=True, exist_ok=True)
                names = [
                    "circuit.png",
                    "counts.png",
                    "reconstruction.png",
                    "probabilities.png",
                    "validation.json",
                    "transpiled_circuit.txt",
                ]
                if folder == "audio":
                    names.extend(["original.wav", "reconstructed.wav"])
                for name in names:
                    copy2(assets / name, target / name)
                metrics = json.loads((assets / "validation.json").read_text(encoding="utf-8"))
                chapter = ROOT / "learning" / language / folder / f"{slug}.md"
                content = chapter.read_text(encoding="utf-8")
                if content.count("<!-- LAB_METRICS -->") != 1:
                    raise RuntimeError(f"Missing or duplicate metrics placeholder: {chapter}")
                table = metrics_table(metrics, language)
                chapter.write_text(content.replace("<!-- LAB_METRICS -->", table), encoding="utf-8")
                copy2(executed, target / "executed.ipynb")
        print(f"Validated and generated {slug} (en/fa)")


if __name__ == "__main__":
    main()
