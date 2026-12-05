"""Execute workshop notebooks and publish reproducible bilingual evidence."""

import json
from pathlib import Path
from shutil import copy2
from statistics import mean, stdev
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
WORKSHOPS = {
    "audio": ["FRQA"],
    "image": ["FRQI", "NEQR"],
}


def format_result(report, language):
    fa = language == "fa"
    header = (
        "| روش | اندازه‌گیری | پوشش (میانگین ± SD) | MAE شرطی | کسر دقیق کل |"
        if fa
        else "| Method | Shots | Coverage (mean ± SD) | Conditional MAE | Exact fraction |"
    )
    lines = [header, "|---|---:|---:|---:|---:|"]
    for name in report["resources"]:
        for shots in report["budgets"]:
            runs = [r for r in report["runs"] if r["method"] == name and r["shots"] == shots]
            coverage = [r["coverage"] for r in runs]
            errors = [r["conditional_mae"] for r in runs if r["conditional_mae"] is not None]
            exact = mean(r["exact_fraction_all"] for r in runs)
            mae = f"{mean(errors):.4g}" if errors else "—"
            lines.append(
                f"| {name} | {shots} | {mean(coverage):.3f} ± {stdev(coverage):.3f} "
                f"| {mae} | {exact:.3f} |"
            )
    lines.extend(
        ["", "| Method | Qubits | Fidelity | Basis CX | Basis depth |", "|---|---:|---:|---:|---:|"]
    )
    for name, result in report["resources"].items():
        lines.append(
            f"| {name} | {result['qubits']} | {result['state_fidelity']:.10g} "
            f"| {result['basis_cx']} | {result['basis_depth']} |"
        )
    if "quantization_mae" in report:
        label = "خطای کوانتیزه / بازسازی نرمال‌شده" if fa else "Quantization / reconstruction MAE"
        lines.extend(
            [
                "",
                f"**{label}:** {report['quantization_mae']:.6g} / "
                f"{report['reconstruction_mae']:.6g}",
            ]
        )
    return "\n".join(lines)


def main():
    reports = {}
    for slug, methods in WORKSHOPS.items():
        source = ROOT / "notebooks" / "learning" / f"{slug}-workshop.ipynb"
        notebook = nbformat.read(source, as_version=4)
        with TemporaryDirectory() as work:
            notebook = NotebookClient(
                notebook,
                timeout=300,
                kernel_name="python3",
                resources={"metadata": {"path": work}},
            ).execute()
            assets = Path(work) / "artifacts"
            executed = Path(work) / "executed.ipynb"
            nbformat.write(notebook, executed)
            report = json.loads((assets / "report.json").read_text(encoding="utf-8"))
            reports[slug] = report
            assert len(report["runs"]) == len(methods) * 4 * 3
            assert set(report["resources"]) == set(methods)
            for run in report["runs"]:
                assert sum(run["counts"].values()) == run["shots"]
            assert all(r["state_fidelity"] > 1 - 1e-10 for r in report["resources"].values())
            files = ["report.json", "comparison.png", "sweep.png"]
            files.extend(f"{name}_circuit.txt" for name in methods)
            if slug == "audio":
                files.extend(["reference.wav", "quantized.wav", "reconstructed.wav"])
            for language in ("en", "fa"):
                target = ROOT / "learning" / language / "assets" / "workshops" / slug
                target.mkdir(parents=True, exist_ok=True)
                for name in files:
                    copy2(assets / name, target / name)
                copy2(executed, target / "executed.ipynb")
                chapter = ROOT / "learning" / language / "workshops" / f"{slug}.md"
                content = chapter.read_text(encoding="utf-8")
                assert content.count("<!-- WORKSHOP_RESULTS -->") == 1
                table = '<div class="workshop-results" markdown>\n\n'
                table += format_result(report, language) + "\n\n</div>"
                updated = content.replace("<!-- WORKSHOP_RESULTS -->", table)
                chapter.write_text(updated, encoding="utf-8")
        print(f"Validated {slug} workshop: {len(report['runs'])} actual Aer runs")

    for language in ("en", "fa"):
        fa = language == "fa"
        sections = []
        for slug, report in reports.items():
            label = ("صوت دوره‌ای" if slug == "audio" else "تصویر خاکستری") if fa else slug.title()
            sections.append(f"## {label}\n\n" + format_result(report, language))
        center = ROOT / "learning" / language / "research" / "center.md"
        text = center.read_text(encoding="utf-8")
        assert text.count("<!-- BENCHMARK_CENTER -->") == 1
        center.write_text(
            text.replace("<!-- BENCHMARK_CENTER -->", "\n\n".join(sections)), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
