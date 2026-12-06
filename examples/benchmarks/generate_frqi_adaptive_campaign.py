"""Export the frozen analytic feasibility campaign and raw batches."""

import argparse
import json
from pathlib import Path

from qseb.benchmarks.frqi_adaptive_campaign import adaptive_campaign

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result = adaptive_campaign()
    (args.output_dir / "analytic.json").write_text(json.dumps(result), encoding="utf-8")
    keys = ("sampler", "fixed_allocations", "summary", "offline_preparations", "seconds")
    summary = {k: result[k] for k in keys}
    print(json.dumps(summary, indent=2))
    (args.output_dir / "analytic-summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
