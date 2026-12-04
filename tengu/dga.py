#!/usr/bin/env python3
import argparse
import re
from datetime import date, datetime, timezone

TLDS = (".space", ".online", ".site", ".xyz", ".top")
MULT = 1103515245
INC = 12345


def parse_date(value):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise argparse.ArgumentTypeError("expected YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc))


def lcg(state):
    return (MULT * state + INC) & 0xFFFFFFFF


def seed_from_date(d):
    return d.year * 10000 + d.month * 100 + d.day


def generate(seed):
    state = seed & 0xFFFFFFFF
    letters = []
    for _ in range(12):
        state = lcg(state)
        letters.append(chr(ord("a") + (state >> 16) % 26))
    state = lcg(state)
    return "".join(letters) + TLDS[(state >> 16) % len(TLDS)]


def main():
    ap = argparse.ArgumentParser(description="Tengu daily DGA (offline)")
    ap.add_argument("-d", "--date", type=parse_date,
                    default=datetime.now(timezone.utc).date())
    ap.add_argument("-s", "--seed", type=int, default=None)
    args = ap.parse_args()
    seed = seed_from_date(args.date) if args.seed is None else args.seed
    print(generate(seed))


if __name__ == "__main__":
    main()
