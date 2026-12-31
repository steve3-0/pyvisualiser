"""Compare two rendered screenshots and report useful visual-regression metrics.

Usage:
    python tests/phase10/tools/compare_render.py baseline.png current.png

Images must have identical dimensions. This utility reports metrics only; it does
not decide whether a cross-GPU difference is acceptable.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops


def compare(baseline_path: Path, current_path: Path) -> dict[str, float | int]:
    baseline = np.asarray(Image.open(baseline_path).convert("RGBA"), dtype=np.int16)
    current = np.asarray(Image.open(current_path).convert("RGBA"), dtype=np.int16)

    if baseline.shape != current.shape:
        raise ValueError(
            f"Image dimensions differ: baseline={baseline.shape}, current={current.shape}"
        )

    delta = np.abs(baseline - current)
    pixel_delta = np.max(delta, axis=2)
    changed = pixel_delta > 0

    return {
        "width": int(baseline.shape[1]),
        "height": int(baseline.shape[0]),
        "changed_pixel_percent": float(changed.mean() * 100.0),
        "mean_absolute_channel_error": float(delta.mean()),
        "p95_absolute_channel_error": float(np.percentile(delta, 95)),
        "maximum_channel_error": int(delta.max()),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("current", type=Path)
    args = parser.parse_args()

    for key, value in compare(args.baseline, args.current).items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
