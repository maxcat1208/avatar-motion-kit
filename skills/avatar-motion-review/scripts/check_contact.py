"""Measure slip on a flat static surface, with one track per foot."""
import argparse
import json
from math import dist, isfinite
from pathlib import Path


def number(x):
    return type(x) in (float, int) and isfinite(x)


def measure(frames):
    if not isinstance(frames, list) or not frames or not isinstance(frames[0], list):
        raise ValueError("Expected a nonempty array of frames")
    active = [None] * len(frames[0])
    pairs = 0
    max_step = max_drift = 0.0
    for row in frames:
        if not isinstance(row, list) or len(row) != len(active):
            raise ValueError("Keep foot order and track count fixed")
        for foot, sample in enumerate(row):
            if sample is None:
                active[foot] = None
                continue
            if not isinstance(sample, dict):
                raise ValueError("Expected null or a contact")
            pivot, pos = sample.get("pivot"), sample.get("point")
            if not (number(pivot) or isinstance(pivot, str) and pivot):
                raise ValueError("A stable heel/toe identifier is required")
            if not isinstance(pos, list) or len(pos) != 3 or not all(map(number, pos)):
                raise ValueError("point must be three finite world coordinates")
            point = (pos[0], pos[2])
            prev = active[foot]
            if prev and prev[0] == pivot:
                origin = prev[1]
                pairs += 1
                max_step = max(max_step, dist(point, prev[2]))
                max_drift = max(max_drift, dist(point, origin))
            else:
                origin = point
            active[foot] = (pivot, origin, point)
    if not pairs:
        raise ValueError("No same-pivot stance pairs to compare")
    return dict(pairs=pairs, max_step=max_step, max_drift=max_drift)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clip", type=Path)
    parser.add_argument("--max-drift", type=float)
    args = parser.parse_args()
    if args.max_drift is not None and (not number(args.max_drift) or args.max_drift < 0):
        parser.error("Use a finite nonnegative drift limit")
    try:
        result = measure(json.loads(args.clip.read_text(encoding="utf8")))
    except (ValueError, OverflowError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result))
    return int(args.max_drift is not None and result["max_drift"] > args.max_drift)


if __name__ == "__main__":
    raise SystemExit(main())
