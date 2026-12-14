import argparse
import hashlib
import struct
from datetime import date, datetime, timezone

TLDS = ["com", "net", "org"]


def label_for(day, seed):
    timestamp = (day - date(1970, 1, 1)).days * 86400
    data = seed.encode("utf-8") + struct.pack("<q", timestamp)
    label = hashlib.sha1(data).hexdigest()
    if "0" <= label[0] <= "9":
        digit_sum, rest = 0, timestamp
        while rest > 0:
            digit_sum += rest % 10
            rest //= 10
        label = chr(ord("a") + digit_sum % 26) + label[1:]
    return label


def generate(day, seed):
    label = label_for(day, seed)
    return [f"{label}.{tld}" for tld in TLDS]


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-d", "--date", help="UTC date YYYY-MM-DD (default: today, UTC)")
    parser.add_argument("-s", "--seed", default="us", help="seed characters (default: us)")
    args = parser.parse_args()
    if args.date:
        day = datetime.strptime(args.date, "%Y-%m-%d").date()
    else:
        day = datetime.now(timezone.utc).date()
    for domain in generate(day, args.seed):
        print(domain)


if __name__ == "__main__":
    main()
