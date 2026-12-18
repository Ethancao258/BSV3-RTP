"""Offline screening for issue #7. No robot commands, no production release."""
import csv
import math
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path
import sys

HEADER = "attempt,ref_a_g,ref_ab_g,order_ok,returned,manual,wrong,repeat,drop,collision,spill,false_release,seconds".split(",")
STOP = HEADER[6:12]


def value(raw):
    x = Decimal(raw)
    if not x.is_finite() or not 0 <= x <= 100000 or x.as_tuple().exponent < -6:
        raise ValueError("invalid measurement")
    return x


def audit(rows):
    reasons = Counter()
    times = []
    good = 0
    for i, r in enumerate(rows, 1):
        if set(r) != set(HEADER) or r["attempt"] != str(i) or i > 100:
            raise ValueError("expected consecutive attempts 1..100")
        if any(r[k] not in ("0", "1") for k in HEADER[3:12]):
            raise ValueError(f"attempt {i}: missing or invalid flag")
        critical = [k for k in STOP if r[k] == "1"]
        if critical:
            return f"STOP attempt {i}: {', '.join(critical)}"
        elapsed = value(r["seconds"])
        if not elapsed:
            raise ValueError("missing elapsed time")
        times.append(elapsed)
        problems = [k for k in HEADER[3:5] if r[k] != "1"]
        if r["manual"] == "1":
            problems.append("manual")
        if not r["ref_a_g"] or not r["ref_ab_g"]:
            problems.append("missing_mass")
        else:
            a, ab = value(r["ref_a_g"]), value(r["ref_ab_g"])
            if abs(a - 50) > 2:
                problems.append("A")
            if abs(ab - a - 20) > 2:
                problems.append("B")
        reasons.update(problems)
        good += int(not problems)
    n = len(times)
    if n != 100:
        return f"INCOMPLETE {n}/100"
    state = "REVIEW" if good >= 95 else "HOLD"
    return f"{state} {good}/100 p95_s={sorted(times)[94]} reasons={dict(reasons)}"


def screen(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEADER:
            raise ValueError("unexpected columns")
        return audit(reader)


def optics(width_px, hfov_deg, distance_mm):
    if not all(math.isfinite(x) and x > 0 for x in (width_px, hfov_deg, distance_mm)) or hfov_deg >= 180:
        raise ValueError("invalid pinhole camera")
    focal_px = width_px / (2 * math.tan(math.radians(hfov_deg / 2)))
    return focal_px * (4 * 25.4 / 203) / distance_mm


if __name__ == "__main__":
    try:
        if len(sys.argv) == 2:
            result = screen(sys.argv[1])
            print(result)
            sys.exit(0 if result.startswith("REVIEW ") else 1)
        if len(sys.argv) == 4:
            print(f"{optics(*map(float, sys.argv[1:])):.3f} px/module (ideal, front facing)")
        else:
            sys.exit("audit.py trials.csv OR audit.py width_px hfov_deg distance_mm")
    except (OSError, ValueError, InvalidOperation, TypeError, csv.Error) as err:
        sys.exit(f"INVALID: {err}")
