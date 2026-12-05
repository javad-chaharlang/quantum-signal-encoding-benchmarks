"""Export raw paired FRQI noise evidence and summaries."""

import argparse
import json
from pathlib import Path

from qseb.benchmarks.frqi_noise_campaign import noise_campaign

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sampler", choices=("analytic", "aer"), default="aer")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    result = noise_campaign(args.sampler)
    (args.output_dir / f"{args.sampler}.json").write_text(json.dumps(result), encoding="utf-8")
    summary = {k: v for k, v in result.items() if k not in ("groups", "trials")}
    print(json.dumps(summary, indent=2))
    (args.output_dir / f"{args.sampler}-summary.json").write_text(
        json.dumps(summary, indent=2), encoding="utf-8"
    )
