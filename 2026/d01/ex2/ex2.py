#!/usr/bin/env python

import collections
import math
import sys


def solve(input: str) -> int:
    def parse(input: str) -> list[int]:
        return [int(n) for n in input.splitlines()]

    ids = parse(input)
    counts = collections.Counter(ids)
    return math.prod(n for n, _ in counts.most_common()[-3:])


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
