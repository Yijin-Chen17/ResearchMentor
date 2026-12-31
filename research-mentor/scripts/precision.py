"""Conditional interval arithmetic, never a decision or a sample-size guarantee."""
from fractions import Fraction
from math import ceil, sqrt
import re


def _number(text):
    if not re.fullmatch(r"[+-]?[0-9]{1,15}(?:\.[0-9]{1,12})?", text):
        raise ValueError("Use a finite decimal in a common effect unit")
    return Fraction(text)


def inspect(args):
    if args.integrity != "checked":
        return dict(relation=None, route="repair" if args.integrity == "invalid" else "verify",
                    scope="Verify the inputs before interpreting this interval.")
    if None in (args.lower, args.upper, args.threshold, args.target):
        raise ValueError("Give both bounds, the original threshold and its direction")
    lo, hi, cut = map(_number, (args.lower, args.upper, args.threshold))
    if lo > hi:
        raise ValueError("Lower bound exceeds upper bound")
    low, high = (lo-cut, hi-cut) if args.target == "at-least" else (cut-hi, cut-lo)
    result = dict(relation="inside" if low >= 0 else "excluded" if high < 0 else "unresolved",
                  threshold=args.threshold, target=args.target, interval=[args.lower, args.upper],
                  scope="Inclusive target. Check the original design, precision, protection and population. "
                        "No inference, power calculation or permission for further sampling.")
    extra = (args.n, args.extra, args.half_width)
    if args.iid_scaling or any(v is not None for v in extra):
        if not args.iid_scaling or None in extra:
            raise ValueError("Scaling requires independent units, stable variance, n, extra and target half-width")
        width, goal = (hi - lo) / 2, _number(args.half_width)
        if not (0 < args.n <= 10**12 and 0 <= args.extra <= 10**12 and width > 0 and goal > 0):
            raise ValueError("Check unit counts and positive half-widths")
        needed = ceil(args.n * (width / goal) ** 2)
        result["sensitivity"] = dict(current_n=args.n, extra_cap=args.extra, target_half_width=float(goal),
            projected_half_width=float(width) * sqrt(args.n / (args.n + args.extra)),
            additional_needed=max(0, needed - args.n), within_cap=needed <= args.n + args.extra,
            fresh_study=dict(total_needed=needed, within_cap=needed <= args.extra,
                             projected_half_width=float(width) * sqrt(args.n / args.extra) if args.extra else None),
            assumption="Same design and confidence level, independent units, stable variance, width proportional to 1/sqrt(n).")
    return result
