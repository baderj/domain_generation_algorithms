#!/usr/bin/env python3
import argparse
import hashlib
import re
from datetime import date, datetime, timezone

DEFAULT_SEED = "a9f8b7c6e5d4f3a2b1c8d7e6f5g4h3i2j1k9l8m7n6o5p4q"
PREFIX = "aki"
SUFFIX = ".zapto.org"


def parse_date(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise argparse.ArgumentTypeError("expected YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc))


def generate_domains(day, seed=DEFAULT_SEED):
    """Return the list of domains the malware derives for `day` (always one)."""
    stamp = "%04d%02d%02d" % (day.year, day.month, day.day)
    digest = hashlib.md5((seed + stamp).encode("utf-8")).hexdigest()
    return [(PREFIX + digest[:8] + SUFFIX).lower()]


def main():
    ap = argparse.ArgumentParser(description="Reference DGA (one domain per day)")
    ap.add_argument("-d", "--date", type=parse_date,
                    default=datetime.now(timezone.utc).date(),
                    help="date as YYYY-MM-DD (default: today, UTC)")
    ap.add_argument("-s", "--seed", default=DEFAULT_SEED,
                    help="seed string (default: value embedded in the samples)")
    args = ap.parse_args()
    for domain in generate_domains(args.date, args.seed):
        print(domain)


if __name__ == "__main__":
    main()
