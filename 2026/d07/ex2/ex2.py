#!/usr/bin/env python

import sys
from typing import NamedTuple

import z3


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

    def parse(input: str) -> list[tuple[str, Loc]]:
        # Input is sneaky, has "redundant" instructions that refer to the same variable
        return list(map(parse_line, input.splitlines()))

    def find(instructions: list[tuple[str, Loc]], dest: str) -> Point:
        solver = z3.Solver()
        ints: dict[str, z3.ArithRef] = {}

        var = lambda n: ints.setdefault(n, z3.Real(n))

        for n, loc in instructions:
            match loc:
                case LocAt(p):
                    for c in ("x", "y"):
                        solver.add(var(f"{n}_{c}") == getattr(p, c))
                case LocDelta(delta, rel_to):
                    for c in ("x", "y"):
                        solver.add(
                            var(f"{n}_{c}")
                            == (var(f"{rel_to}_{c}") + getattr(delta, c))
                        )
                case LocMid(start, end):
                    for c in ("x", "y"):
                        solver.add(
                            (var(f"{n}_{c}") * 2)
                            == (var(f"{start}_{c}") + var(f"{end}_{c}"))
                        )

        assert solver.check() == z3.sat  # Sanity check
        return Point(*(solver.model().eval(var(f"{dest}_{c}")) for c in ("x", "y")))  # type: ignore

    instructions = parse(input)
    return find(instructions, "X")


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
