import argparse

SUFFIXES = [  # Class1.list_0
    "hopto.org", "3utilities.com", "bounceme.net", "ddnsking.com",
    "gotdns.ch", "freedynamicdns.org", "myftp.org", "webhop.me",
    "top", "cc",
]

LABELS = [  # Class1.list_1, 26 entries, "2nvweq9sk4l2o91" appears twice
    "vviukjdsjnj25i5", "wwuttenwgyui3s1", "vvuuunwwgyuigi2",
    "8jfdbwglwi6ns92", "vvu8ghu9oij25i4", "91kdy4fjnqtphj2",
    "z8hd74jqpxt19zq", "7xqmvqlqtn5sjr3", "3wljf82qhtyeqow",
    "0avxwqpqjtwkq21", "mqlw8tj29dlqt91", "xqpw71fnqtwe81v",
    "7nvweq9tqyweo91", "q9dpwljfqt9qh4v", "tyqwpnfqht82qlo",
    "vqpw74fqnzqtqe1", "kqpw8tj2qtph2l9", "2nvweq9uqywio91",
    "29dpwljuqt9ih4v", "2yqwpnfuht8iqlo", "2qpw74fskwl4qe1",
    "2nvweq9sk4l2o91", "29dpwljsel2h4tv", "2yqwpnfskfl2qlo",
    "2qpw74fskf22qe1", "2nvweq9sk4l2o91",
]


class NetFrameworkRandom:
    """System.Random (.NET Framework / legacy seeded algorithm, Knuth subtractive)."""

    MBIG = 2147483647
    MSEED = 161803398

    def __init__(self, seed: int):
        seed_array = [0] * 56
        subtraction = self.MBIG if seed == -2**31 else abs(seed)
        mj = self.MSEED - subtraction
        seed_array[55] = mj
        mk = 1
        for i in range(1, 55):
            ii = (21 * i) % 55
            seed_array[ii] = mk
            mk = mj - mk
            if mk < 0:
                mk += self.MBIG
            mj = seed_array[ii]
        for _ in range(4):
            for i in range(1, 56):
                seed_array[i] -= seed_array[1 + (i + 30) % 55]
                # C# int32 wrap-around
                seed_array[i] = (seed_array[i] + 2**31) % 2**32 - 2**31
                if seed_array[i] < 0:
                    seed_array[i] += self.MBIG
        self.seed_array = seed_array
        self.inext = 0
        self.inextp = 21

    def _internal_sample(self) -> int:
        inext = self.inext + 1
        if inext >= 56:
            inext = 1
        inextp = self.inextp + 1
        if inextp >= 56:
            inextp = 1
        ret = self.seed_array[inext] - self.seed_array[inextp]
        if ret == self.MBIG:
            ret -= 1
        if ret < 0:
            ret += self.MBIG
        self.seed_array[inext] = ret
        self.inext, self.inextp = inext, inextp
        return ret

    def next(self, max_value: int) -> int:
        return int(self._internal_sample() * (1.0 / self.MBIG) * max_value)


def all_hostnames():
    seen = []
    for label in LABELS:
        for suffix in SUFFIXES:
            host = f"{label}.{suffix}"
            if host not in seen:
                seen.append(host)
    return seen


def pick_sequence(tick_count: int, attempts: int):
    rnd = NetFrameworkRandom(tick_count)
    for _ in range(attempts):
        label = LABELS[rnd.next(len(LABELS))]
        suffix = SUFFIXES[rnd.next(len(SUFFIXES))]
        yield f"{label}.{suffix}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("-s", "--seed", type=int, default=None,
                        help="Environment.TickCount when the C2 loop created its Random "
                             "(no fixed seed in the sample; omit to list all 250 hostnames)")
    parser.add_argument("-n", "--attempts", type=int, default=10,
                        help="number of connection attempts to replay with --seed (default 10)")
    args = parser.parse_args()

    if args.seed is None:
        for host in all_hostnames():
            print(host)
    else:
        for host in pick_sequence(args.seed, args.attempts):
            print(host)


if __name__ == "__main__":
    main()
