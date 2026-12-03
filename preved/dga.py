#!/usr/bin/env python3
"""Offline reference implementation of the two domain generators in stage-2.bin.

-v 1  Reachability-probe generator: 5-14 random letters + one of nine TLDs,
      driven by a 32-bit state (the malware seeds it from the tick count,
      process id and thread id). One domain per 30 s loop iteration, so at
      most 2880 per day. The default state reproduces icmok.tk.
-v 2  C2 generator: pronounceable name from a 32-bit seed + ".biz". The
      seed starts at 0x33ABD8F4 (utbidet-ugeas.biz) and becomes
      CRC32(previous name) after 48 hours without a C2 answer. One domain
      per 48 hours.

No network access. The malware does not use the calendar date.
"""
import argparse
import zlib

M = 0xFFFFFFFF

# ---- generator 1: random-label probe -------------------------------------
TLDS = ("cd", "mp", "museum", "nu", "pw", "st", "tk", "vg", "ws")


def prng(state, scratch):
    """state' = lo32 * hi32 of the first 8 bytes of sprintf("%X", state).

    The 16-byte stack buffer is not cleared, so for states below 0x10000000
    the bytes behind the NUL are whatever the previous call left there.
    `scratch` models those 8 bytes and persists between calls.
    """
    text = b"%X\0" % state
    n = min(len(text), 8)
    scratch[:n] = text[:n]
    lo = int.from_bytes(bytes(scratch[0:4]), "little")
    hi = int.from_bytes(bytes(scratch[4:8]), "little")
    return (lo * hi) & M


def probe_domain(state, scratch):
    state = prng(state, scratch)
    length = 5 + state % 10
    label = []
    for _ in range(length):
        state = prng(state, scratch)
        label.append(chr(ord("a") + state % 26))
    state = prng(state, scratch)
    return "".join(label) + "." + TLDS[state % 9], state


# ---- generator 2: seeded pronounceable name ------------------------------
ONSET = ("a", "e", "i", "o", "u", "ea", "ou", "")
NUCLEUS = ("ea", "oa", "e", "i", "a", "oo", "u", "o")
C1 = "xbcdfghklmnprstv"
C2 = "tnrxvmscphkgbftd"
C3 = "sdcmbxtrgkhpvtfn"


def syllable_name(seed):
    s = seed & M
    out = (ONSET[s & 7] + C1[(s >> 3) & 15] + C1[(s >> 7) & 15]
           + NUCLEUS[(s >> 11) & 7] + C2[(s >> 14) & 15]
           + NUCLEUS[(s >> 18) & 7] + C3[(s >> 21) & 15])
    if s & 0x2000000:
        top = s >> 26
        mix = (top | ((~s << 3) & M)) >> 3
        out += "-" + ONSET[top & 7] + C2[mix & 15]
        mix >>= 4
        out += NUCLEUS[mix & 7] + C3[(mix >> 1) & 7]
    return out


def c2_chain(seed, count):
    for _ in range(count):
        name = syllable_name(seed)
        yield name + ".biz"
        seed = zlib.crc32(name.encode()) & M


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("-v", "--version", type=int, choices=(1, 2), default=1,
                   help="1 = probe generator (default), 2 = C2 generator")
    p.add_argument("-s", "--seed", type=lambda x: int(x, 0),
                   help="start state (v1 default 0x11E04A87, v2 default 0x33ABD8F4)")
    p.add_argument("-n", "--count", type=int,
                   help="domains to print (v1 default 2880 = one day, v2 default 1)")
    p.add_argument("--scratch", type=bytes.fromhex, default=bytes(8),
                   help="v1: 8 stack bytes (16 hex digits) left over before the first "
                        "call; only matters if a state is below 0x10000000")
    a = p.parse_args()
    if a.version == 1:
        state = a.seed if a.seed is not None else 0x11E04A87
        count = a.count if a.count is not None else 2880
        scratch = bytearray(a.scratch)
        for _ in range(count):
            domain, state = probe_domain(state & M, scratch)
            print(domain)
    else:
        seed = a.seed if a.seed is not None else 0x33ABD8F4
        for domain in c2_chain(seed & M, a.count if a.count is not None else 1):
            print(domain)


if __name__ == "__main__":
    main()
