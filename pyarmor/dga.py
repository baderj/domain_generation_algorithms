#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = ["pybase62"]
# ///
"""Enumerate the Windows JDownloader bot's DGA candidates offline."""

import argparse
from datetime import date
from hashlib import sha256

import base62


SEEDS = ("XNerWs4I", "e55gegnW", "RjWN0Y9m", "AemOU1co")
TLDS = (
    "top", "cfd", "sbs", "lat", "win", "cyou", "xyz",
    "icu", "casa", "site", "space", "com", "net", "org",
)


def parse_date(value: str) -> date:
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() == value:
            return parsed
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("expected a date in YYYY-MM-DD format")


def domain_label(day: date, seed: str) -> str:
    # The bot combines the calendar year with the ISO week number.
    material = f"{day.year}_{day.isocalendar().week}_{seed}"
    digest_prefix = sha256(material.encode("utf-8")).hexdigest()[:11]
    # Base62-encode the ASCII bytes of the hex prefix (not the digest bytes).
    return base62.encodebytes(digest_prefix.encode("ascii")).lower()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-d", "--date", type=parse_date, default=date.today(),
        help="date in YYYY-MM-DD format (default: today)",
    )
    parser.add_argument(
        "-s", "--seed", metavar="SEED",
        help=f"generate for one seed (default: all sample seeds: {', '.join(SEEDS)})",
    )
    args = parser.parse_args()
    seeds = SEEDS if args.seed is None else (args.seed,)
    labels = [domain_label(args.date, seed) for seed in seeds]

    # The sample iterates TLDs first and seeds second.
    for tld in TLDS:
        for label in labels:
            print(f"{label}.{tld}")


if __name__ == "__main__":
    main()
