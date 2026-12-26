"""Review a cyclic knee trajectory and optional sole contacts. Standard library only."""
import argparse
import json
import math
from pathlib import Path


def finite(x):
    return type(x) in (int, float) and math.isfinite(x)


def audit(data, start=.9, stop=.025):
    if not isinstance(data, dict):
        raise ValueError("Expected a JSON object")
    period, knee = data.get("period"), data.get("knee")
    if not finite(period) or period <= 0:
        raise ValueError("period must be positive seconds")
    if not isinstance(knee, list) or len(knee) < 40 or not all(map(finite, knee)):
        raise ValueError("Supply at least 40 finite, uniformly sampled knee positions")
    if not 0 < stop < start < 1:
        raise ValueError("Window must straddle heel contact: 0 < stop < start < 1")
    n = len(knee)
    first = math.ceil(n*start)
    if n-first < 2:
        raise ValueError("Too few pre-contact samples in window")
    ids = list(range(first, n)) + list(range(math.floor(stop*n)+1))
    # The loop omits the repeated endpoint. Include both neighbours of sample 0.
    def curvature(i):
        return abs(knee[i-1] - 2*knee[i] + knee[(i+1) % n])
    peak = max(ids, key=curvature)
    retreat = [knee[(i+1)%n]-knee[i] for i in range(first, n)]
    result = dict(samples=n, period=period, peak_phase=peak/n,
                  peak_second_difference=round(curvature(peak), 7),
                  peak_acceleration=round(curvature(peak)*(n/period)**2, 5),
                  forward_rebound=round(sum(max(0,x) for x in retreat), 7))
    if "sole" in data or "stance" in data:
        h, mask = data.get("sole"), data.get("stance")
        if not (isinstance(h,list) and isinstance(mask,list) and len(h)==len(mask)==n
                and all(map(finite,h)) and all(type(x) is bool for x in mask) and any(mask)):
            raise ValueError("sole and stance must match knee length and contain a contact")
        result.update(min_clearance=min(h), stance_error=max(abs(v) for v,s in zip(h,mask) if s))
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("clips", type=Path, nargs="+")
    p.add_argument("--start",type=float,default=.9,help="Start phase before contact")
    p.add_argument("--stop",type=float,default=.025,help="End phase after wrap")
    p.add_argument("--max-acceleration",type=float,help="Optional project-specific gate in distance/s^2")
    p.add_argument("--max-contact-error",type=float,help="Optional gate in model distance")
    args=p.parse_args()
    for limit in [args.max_acceleration, args.max_contact_error]:
        if limit is not None and (not finite(limit) or limit<0):
            p.error("Limits must be finite and nonnegative")
    failed=False
    for clip in args.clips:
        try:
            raw=json.loads(clip.read_text(encoding="utf-8"))
            row=audit(raw,args.start,args.stop)
            if args.max_acceleration is not None:
                failed |= row["peak_acceleration"]>args.max_acceleration
            if args.max_contact_error is not None:
                if "sole" not in raw:
                    raise ValueError("Contact gate requires sole and stance")
                failed |= max(-row["min_clearance"],row["stance_error"])>args.max_contact_error
            print(json.dumps(dict(clip=clip.name,**row),ensure_ascii=False))
        except (ValueError,OverflowError,OSError) as exc:
            p.error(f"{clip.name}: {exc}")
    return int(failed)


if __name__=="__main__":
    raise SystemExit(main())
