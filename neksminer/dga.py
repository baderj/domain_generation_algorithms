#!/usr/bin/env python3
"""
Offline reference implementation of the domain generation algorithm
of NeksMiner 
"""
import argparse
import datetime
import hashlib

SEED = "0023abc1423"
TLD = ".pw"
MAX_INDEX = 80          # counter values 0..80 are reachable before reset
PREFIX_LEN = 10         # Copy(pos=0, count=11) -> 10 characters


def generate(date, seed):
    period = "{:02d}-{:d}".format(date.month, date.year)
    for i in range(MAX_INDEX + 1):
        data = (seed + period + str(i)).encode("latin-1")
        digest = hashlib.md5(data).hexdigest().upper()
        yield digest[:PREFIX_LEN].lower() + TLD


def main():
    ap = argparse.ArgumentParser(description="dhelper.exe (.pw) DGA - offline reference")
    ap.add_argument("-d", "--date", help="date as YYYY-MM-DD (default: today)")
    ap.add_argument("-s", "--seed", default=SEED,
                    help="configuration seed (default: %(default)s)")
    args = ap.parse_args()

    date = (datetime.datetime.strptime(args.date, "%Y-%m-%d").date()
            if args.date else datetime.date.today())
    for domain in generate(date, args.seed):
        print(domain)


if __name__ == "__main__":
    main()
