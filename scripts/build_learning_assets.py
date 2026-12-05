"""Execute the bilingual teaching notebooks and generate shared site assets."""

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


def main():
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
                for name in ("circuit.png", "counts.png", "reconstruction.png"):
                    copy2(assets / name, target / name)
                copy2(executed, target / "executed.ipynb")
        print(f"Validated and generated {slug} (en/fa)")


if __name__ == "__main__":
    main()
