#!/usr/bin/env python3
"""SUOMIRAT DGA (Elastic Security Labs, 2026-12-18).  """
import argparse
from datetime import datetime, timezone

PREFIXES = ("azure cloud sync win micro sys tele host cdn api edge core net web "
            "app data link node base stat ops global auth login portal").split()
SUFFIXES = ("update service metrics drive store mail box run task job guard cast "
            "stream flow byte bit hex hash crypt key pass token cert sign trust").split()
TLDS = (".com", ".net")
MASK = (1 << 64) - 1
WINDOW = 0x2A300  # 48 hours


def xorshift64(x):
    x ^= (x << 13) & MASK
    x ^= x >> 7
    x ^= (x << 17) & MASK
    return x


def bucket_domains(bucket):
    state = (bucket * 2654435761) & MASK or 1
    for tld in TLDS:
        state = xorshift64(state)
        prefix = PREFIXES[state % 25]
        state = xorshift64(state)
        suffix = SUFFIXES[state % 25]
        state = xorshift64(state)
        yield f"{prefix}{suffix}{1000 + state % 9000}{tld}"


def dga(when):
    """Six candidates in malware order: current, previous, next window."""
    bucket = max(0, int(when.timestamp())) // WINDOW
    return [d for off in (0, -1, 1) for d in bucket_domains(bucket + off)]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("-d", "--date", help="UTC date/time, ISO format (default: now)")
    a = p.parse_args()
    t = datetime.fromisoformat(a.date) if a.date else datetime.now(timezone.utc)
    if t.tzinfo is None:
        t = t.replace(tzinfo=timezone.utc)
    print("\n".join(dga(t)))
