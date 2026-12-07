#!/usr/bin/env python

import sys
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int


class LocAt(NamedTuple):
    pos: Point


class LocDelta(NamedTuple):
    delta: Point
    rel_to: str


class LocMid(NamedTuple):
    start: str
    end: str


type Loc = LocAt | LocDelta | LocMid


def solve(input: str) -> Point:
    def parse_line(input: str) -> tuple[str, Loc]:
        name, *tokens = input.split()
        loc: Loc
        if tokens[1] == "at":
            loc = LocAt(Point(*map(int, tokens[2].split(","))))
        elif tokens[2] == "from":
            loc = LocDelta(Point(*map(int, tokens[1].split(","))), tokens[3])
        elif tokens[1] == "between":
            loc = LocMid(tokens[2], tokens[4])
        else:
            assert False  # Sanity check
        return name, loc

    def parse(input: str) -> dict[str, Loc]:
        return {n: loc for n, loc in map(parse_line, input.splitlines())}

    def find(instructions: dict[str, Loc], dest: str) -> Point:
        def helper(dest: str, found: dict[str, Point]) -> Point:
            if (p := found.get(dest)) is not None:
                return p
            match instructions[dest]:
                case LocAt(p):
                    pass
                case LocDelta(delta, rel_to):
                    x, y = helper(rel_to, found)
                    dx, dy = delta
                    p = Point(x + dx, y + dy)
                case LocMid(start, end):
                    x1, y1 = helper(start, found)
                    x2, y2 = helper(end, found)
                    p = Point((x1 + x2) // 2, (y1 + y2) // 2)
            assert p is not None  # Sanity check
            found[dest] = p
            return p

        return helper(dest, {})

    instructions = parse(input)
    return find(instructions, "SHOVEL")


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
