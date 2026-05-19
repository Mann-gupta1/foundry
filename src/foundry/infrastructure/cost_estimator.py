"""Estimate cloud cost for training and inference workloads.

Prices are illustrative on-demand rates (USD/hr) gathered from public docs
as of mid-2025. Always confirm with the cloud calculator before quoting.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from typing import Any

# (instance, gpus, vram_gb_per_gpu, on_demand_usd_per_hr, spot_usd_per_hr)
INSTANCE_TABLE: dict[str, tuple[str, int, int, float, float]] = {
    "aws_g5_xlarge": ("g5.xlarge", 1, 24, 1.006, 0.40),
    "aws_g5_2xlarge": ("g5.2xlarge", 1, 24, 1.212, 0.45),
    "aws_p4d_24xlarge": ("p4d.24xlarge", 8, 40, 32.77, 9.83),
    "aws_p5_48xlarge": ("p5.48xlarge", 8, 80, 98.32, 30.0),
    "gcp_a2_highgpu_1g": ("a2-highgpu-1g", 1, 40, 3.67, 1.10),
    "gcp_a2_highgpu_8g": ("a2-highgpu-8g", 8, 40, 29.39, 8.82),
    "lambda_a10": ("Lambda A10 (24GB)", 1, 24, 0.75, 0.75),
    "lambda_a100_40": ("Lambda A100 (40GB)", 1, 40, 1.10, 1.10),
    "lambda_a100_80": ("Lambda A100 (80GB)", 1, 80, 1.29, 1.29),
    "colab_t4_free": ("Colab T4 (free)", 1, 15, 0.0, 0.0),
}

S3_PER_GB_MONTH = 0.023
EGRESS_PER_GB = 0.09


@dataclass
class TrainingEstimate:
    instance_key: str
    hours: float
    spot: bool
    storage_gb: float
    total_usd: float
    breakdown: dict[str, Any]


def estimate_training(
    instance_key: str,
    hours: float,
    spot: bool = True,
    storage_gb: float = 50.0,
) -> TrainingEstimate:
    if instance_key not in INSTANCE_TABLE:
        raise ValueError(f"Unknown instance: {instance_key}")
    name, _gpus, _vram, on_demand, spot_price = INSTANCE_TABLE[instance_key]
    hourly = spot_price if spot else on_demand
    compute = hourly * hours
    storage = storage_gb * S3_PER_GB_MONTH * (hours / (24 * 30))
    total = compute + storage
    breakdown: dict[str, Any] = {
        "compute_usd": round(compute, 2),
        "storage_usd": round(storage, 4),
        "instance": name,
        "rate_usd_per_hr": hourly,
    }
    return TrainingEstimate(
        instance_key=instance_key,
        hours=hours,
        spot=spot,
        storage_gb=storage_gb,
        total_usd=round(total, 2),
        breakdown=breakdown,
    )


def estimate_inference(
    instance_key: str,
    requests_per_day: int,
    avg_latency_ms: float,
    days: int = 30,
    spot: bool = False,
) -> dict[str, Any]:
    name, _gpus, _vram, on_demand, spot_price = INSTANCE_TABLE[instance_key]
    hourly = spot_price if spot else on_demand
    total_requests = requests_per_day * days
    compute_hours = total_requests * (avg_latency_ms / 1000.0) / 3600.0
    compute = compute_hours * hourly
    return {
        "instance": name,
        "requests": total_requests,
        "compute_hours": round(compute_hours, 2),
        "compute_usd": round(compute, 2),
        "rate_usd_per_hr": hourly,
        "spot": spot,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Foundry cost estimator")
    sub = parser.add_subparsers(dest="cmd", required=True)

    t = sub.add_parser("train")
    t.add_argument("--instance", default="aws_g5_xlarge")
    t.add_argument("--hours", type=float, required=True)
    t.add_argument("--spot", action="store_true")
    t.add_argument("--storage-gb", type=float, default=50.0)

    i = sub.add_parser("inference")
    i.add_argument("--instance", default="aws_g5_xlarge")
    i.add_argument("--requests-per-day", type=int, required=True)
    i.add_argument("--avg-latency-ms", type=float, required=True)
    i.add_argument("--days", type=int, default=30)

    sub.add_parser("list")

    args = parser.parse_args()
    if args.cmd == "train":
        est = estimate_training(
            args.instance,
            args.hours,
            spot=args.spot,
            storage_gb=args.storage_gb,
        )
        print(json.dumps(est.__dict__, indent=2))
    elif args.cmd == "inference":
        out = estimate_inference(
            args.instance,
            args.requests_per_day,
            args.avg_latency_ms,
            days=args.days,
        )
        print(json.dumps(out, indent=2))
    elif args.cmd == "list":
        for key, (name, gpus, vram, od, sp) in INSTANCE_TABLE.items():
            print(
                f"  {key:30s} {name:32s} gpus={gpus} vram={vram}GB "
                f"on_demand=${od}/h spot=${sp}/h"
            )


if __name__ == "__main__":
    main()
