#!/usr/bin/env python

import math
import sys
from typing import NamedTuple, Self


class Input(NamedTuple):
    seed: str
    start: int
    length: int

    @classmethod
    def from_str(cls, input: str) -> Self:
        lines = input.splitlines()
        assert len(lines) == 3  # Sanity check
        _, seed = lines[0].split()
        *_, start = lines[1].split()
        *_, length = lines[2].split()
        return cls(seed, int(start), int(length))


def solve(input: str) -> str:
    def generate_password(seed: str, start: int, length: int) -> str:
        def at(i: int) -> str:
            if i < len(seed):
                return seed[i]
            # Remove the length of the seed for following calculations
            i -= len(seed)
            # Index of the largest triangular number before i
            n = (math.isqrt(i * 8 + 1) - 1) // 2
            base = n * (n + 1) // 2
            # Compute our offset from the triangle base
            offset = i - base
            assert offset >= 0  # Sanity check
            # The letter is the same as this reflected index
            return at(2 * n - offset)

        # The problem is 1-indexed
        start -= 1
        return "".join(at(i) for i in range(start, start + length))

    seed, start, length = Input.from_str(input)
    start += 100000000000000
    return generate_password(seed, start, length)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
