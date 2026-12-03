#!/usr/bin/env python

import sys
from collections.abc import Iterator
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int


def solve(input: str) -> int:
    def parse(input: str) -> set[Point]:
        return {
            Point(x, y)
            for x, line in enumerate(input.splitlines())
            for y, c in enumerate(line)
            if c == "#"
        }

    def count_squares(trees: set[Point]) -> int:
        def candidates() -> Iterator[set[Point]]:
            max_x = max(p.x for p in trees)
            max_y = max(p.y for p in trees)

            # For each corner
            for x, y in trees:
                # For each square that fits
                for i in range(1, min(max_x - x, max_y - y) + 1):
                    corners = ((0, 0), (i, 0), (0, i), (i, i))
                    yield {Point(x + dx, y + dy) for dx, dy in corners}

        return sum(c <= trees for c in candidates())

    trees = parse(input)
    return count_squares(trees)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
