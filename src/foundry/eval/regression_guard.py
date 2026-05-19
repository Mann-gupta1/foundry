"""Block promotion if benchmark scores drop more than threshold."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


def check_regression(
    current: dict[str, float],
    baseline: dict[str, float],
    threshold: float = 0.05,
) -> tuple[bool, list[str]]:
    failures = []
    for metric, base_val in baseline.items():
        cur_val = current.get(metric)
        if cur_val is None or base_val == 0:
            continue
        drop = (base_val - cur_val) / base_val
        if drop > threshold:
            failures.append(f"{metric}: {cur_val:.4f} vs baseline {base_val:.4f} (drop {drop:.1%})")
    return len(failures) == 0, failures


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--current", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--threshold", type=float, default=0.05)
    parser.add_argument("--metric-key", default="domain_eval.exact_match")
    args = parser.parse_args()

    current_data: dict[str, Any] = json.loads(args.current.read_text(encoding="utf-8"))
    baseline_data: dict[str, Any] = json.loads(args.baseline.read_text(encoding="utf-8"))

    keys = args.metric_key.split(".")

    def _drill(data: Any) -> Any:
        node: Any = data
        for k in keys:
            if isinstance(node, dict):
                node = node.get(k)
            else:
                return None
        return node

    cur_raw = _drill(current_data)
    base_raw = _drill(baseline_data)
    if cur_raw is None or base_raw is None:
        print(f"Metric '{args.metric_key}' missing in current or baseline")
        sys.exit(1)

    leaf = keys[-1]
    ok, failures = check_regression(
        {leaf: float(cur_raw)},
        {leaf: float(base_raw)},
        args.threshold,
    )
    if ok:
        print("Regression check PASSED")
        sys.exit(0)
    print("Regression check FAILED:")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1)


if __name__ == "__main__":
    main()
