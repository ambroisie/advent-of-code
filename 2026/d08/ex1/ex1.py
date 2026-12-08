#!/usr/bin/env python

import itertools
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
        def step(seed: str, step: int) -> str:
            return seed + seed[step - 1 :][:step][::-1]

        for i in itertools.count(start=1):
            if len(seed) >= (start + length):
                break
            seed = step(seed, i)
        return seed[start - 1 :][:length]

    seed, start, length = Input.from_str(input)
    return generate_password(seed, start, length)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
