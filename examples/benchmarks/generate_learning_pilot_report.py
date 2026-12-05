"""Execute both held-out synthetic pilot protocols and retain raw evidence."""

import argparse
import json
from pathlib import Path

from qseb.benchmarks.learning_pilots import selection_pilot, steganalysis_pilot

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, function in (("steganalysis", steganalysis_pilot), ("selection", selection_pilot)):
        result = function()
        (args.output_dir / f"{name}.json").write_text(
            json.dumps(result, indent=2), encoding="utf-8"
        )
        print(name, result.get("methods", result.get("summary")))
