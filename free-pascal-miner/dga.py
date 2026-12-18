import argparse

ALPHABET = "iHRYg79zJXaGw1CF5K0d3vZobhAlx6StUBnjOIMpe2yVuPr4sL8DqmQTkEcWNf"
MASK = 0xFFFFFFFF


class FpcRandom:
    """Free Pascal RTL Random (MT19937, genrand_MT19937 / sgenrand_MT19937)."""

    N, M = 624, 397

    def __init__(self, randseed: int):
        mt = [randseed & MASK]
        for i in range(1, self.N):
            mt.append((1812433253 * (mt[i - 1] ^ (mt[i - 1] >> 30)) + i) & MASK)
        self.mt = mt
        self.mti = self.N

    def genrand(self) -> int:
        mt = self.mt
        if self.mti >= self.N:
            for k in range(self.N):
                y = (mt[k] & 0x80000000) | (mt[(k + 1) % self.N] & 0x7FFFFFFF)
                mt[k] = mt[(k + self.M) % self.N] ^ (y >> 1) ^ (0x9908B0DF if y & 1 else 0)
            self.mti = 0
        y = mt[self.mti]
        self.mti += 1
        y ^= y >> 11
        y ^= (y << 7) & 0x9D2C5680
        y ^= (y << 15) & 0xEFC60000
        y ^= y >> 18
        return y

    def random(self, l: int) -> int:
        # Random(l: longint): high dword of the 64-bit product genrand * l
        return (self.genrand() * l) >> 32


def random_alnum_string(rng: FpcRandom, length: int = 10) -> str:
    return "".join(ALPHABET[rng.random(62)] for _ in range(length))


def probe_names(seed: int, passes: int, variant: str):
    rng = FpcRandom(seed)
    for _ in range(passes):
        lookups = 1 if variant == "nxdomain" else 5
        for _ in range(lookups):
            yield "www." + random_alnum_string(rng) + ".com"
        if variant == "nxdomain":
            random_alnum_string(rng)  # name of the random-mutex check


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-s", "--seed", type=int, default=3972515,
                        help="RandSeed = GetTickCount at start-up (default 3972515, "
                             "recovered from the supplied probe names; the sample has no fixed seed)")
    parser.add_argument("-n", "--passes", type=int, default=128,
                        help="anti-analysis passes to replay; one pass every 3 s (default 128)")
    parser.add_argument("-v", "--version", choices=["nxdomain", "wildcard"], default="nxdomain",
                        help="DNS behaviour: nxdomain = normal resolver (1 probe per pass, default), "
                             "wildcard = fake DNS answering everything (5 probes per pass)")
    parser.add_argument("-l", "--lowercase", action="store_true",
                        help="print names in lowercase as DNS logs usually show them")
    args = parser.parse_args()
    for name in probe_names(args.seed & MASK, args.passes, args.version):
        print(name.lower() if args.lowercase else name)


if __name__ == "__main__":
    main()
