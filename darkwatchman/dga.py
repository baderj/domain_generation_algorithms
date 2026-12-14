#!/usr/bin/env python3
import argparse
import datetime

TLD = [".xyz", ".cfd", ".sbs", ".fun", ".space", ".biz.ua"]
DEFAULT_SEED = "3a4752d2"
STATIC = ["4ad74aab", "bc0324ae", "9243e231", "9e8fae09", "fa2b8b86", "b170e747", "27dd67e8",
          "db49f51f", "80ce6519", "4e577395", "791688a4", "d79046bd", "9203ebc7", "942a8b18",
          "6e93d646", "54f484f2", "d27ef8b8", "bfd8690b", "2d89e015", "d3b79f13"]
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# The sample's polynomial is the decimal constant 4550947623. JScript's XOR
# truncates it to 32 bits, so the effective polynomial is not the standard one.
POLY = 4550947623 & 0xFFFFFFFF

_TABLE = []
for _c in range(256):
    _a = _c
    for _ in range(8):
        _a = (POLY ^ (_a >> 1)) if _a & 1 else (_a >> 1)
    _TABLE.append(_a)


def crc32(s):
    n = 0xFFFFFFFF
    for ch in s:
        n = (n >> 8) ^ _TABLE[(n ^ ord(ch)) & 0xFF]
    return (n ^ 0xFFFFFFFF) & 0xFFFFFFFF


def gmt_date(day):
    # toUTCString().split(" ") parts 0..3 joined: "Fri," "20" "Nov" "2026".
    # Windows Script Host does not zero-pad the day; V8/Node does.
    d = ("%d") % day.day
    return DAYS[day.weekday()] + "," + d + MONTHS[day.month - 1] + str(day.year)


def labels(day, seed=DEFAULT_SEED):
    gd = gmt_date(day)
    return STATIC + ["%08x" % crc32(gd + seed + str(i)) for i in range(100)]


def main():
    ap = argparse.ArgumentParser(description="DarkWatchman CRC-32 DGA (offline reference)")
    ap.add_argument("-d", "--date", help="YYYY-MM-DD (UTC); default: today")
    ap.add_argument("-s", "--seed", default=DEFAULT_SEED,
                    help="salt string (default: %(default)s, the value in the sample)")
    a = ap.parse_args()

    if a.date:
        day = datetime.datetime.strptime(a.date, "%Y-%m-%d").date()
    else:
        day = datetime.datetime.now(datetime.timezone.utc).date()

    for label in labels(day, a.seed):
        for zone in TLD:
            print(label + zone)


if __name__ == "__main__":
    main()
