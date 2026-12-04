"""Reimplementation of the PartisanDNS DGA 


Versions (-v):
  sample-b-token  stage-0b, first candidate source in the main loop: 36-character
            token alphabet, 18 suffixes, every day                 (default)
  sample-b-az     stage-0b, Saturday-only source: a-z alphabet, 18 suffixes
  sample-a-az      stage-0, Saturday-only source: a-z alphabet, 10 suffixes
"""
import argparse
from datetime import date

MASK = 0xFFFFFFFF

AZ = "abcdefghijklmnopqrstuvwxyz"
TOKEN = "gnbz1tof0s9vyciae78rw3hd4pm2luxqk6j5"
TLDS_0B = ("top", "link", "cyou", "pro", "me", "my", "buzz", "info", "space",
           "in", "sbs", "work", "casa", "lol", "lat", "net", "org", "com")
TLDS_0 = ("lol", "lat", "top", "link", "cyou", "in", "sbs", "work", "casa", "com")

VERSIONS = {
    #  name       alphabet suffixes  saturday-only
    "sample-a-az":     (AZ,    TLDS_0,  True),
    "sample-b-az":    (AZ,    TLDS_0B, True),
    "sample-b-token": (TOKEN, TLDS_0B, False),
}
DEFAULT_VERSION = "sample-b-token"
DEFAULT_SEED = 0


def step(x):
    x ^= (x << 13) & MASK
    x ^= x >> 17
    x ^= (x << 5) & MASK
    return x


def date_seed(d):
    yday = d.timetuple().tm_yday - 1
    return ((d.year << 16) | (yday // 7)) & MASK


def label(seed, alphabet):
    state = seed
    length = 6 + step(state) % 7
    out = []
    for _ in range(length):
        state = step(state)
        out.append(alphabet[state % len(alphabet)])
    return "".join(out)


def generate(d, seed, version):
    alphabet, tlds, saturday_only = VERSIONS[version]
    if saturday_only and d.weekday() != 5:
        return []
    sld = label(seed or date_seed(d), alphabet)
    return [f"{sld}.{tld}" for tld in tlds]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-d", "--date", type=date.fromisoformat, default=date.today(),
                    help="date as YYYY-MM-DD (default: today)")
    ap.add_argument("-s", "--seed", type=lambda v: int(v, 0) & MASK, default=DEFAULT_SEED,
                    help="32-bit seed, decimal or 0x-hex (default: 0 = derive from date)")
    ap.add_argument("-v", "--version", choices=VERSIONS, default=DEFAULT_VERSION,
                    help=f"generator variant (default: {DEFAULT_VERSION})")
    args = ap.parse_args()
    for domain in generate(args.date, args.seed, args.version):
        print(domain)


if __name__ == "__main__":
    main()
