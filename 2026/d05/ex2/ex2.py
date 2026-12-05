#!/usr/bin/env python

import enum
import sys
from typing import NamedTuple, Self


class Op(enum.Enum):
    APPEND = enum.auto()
    MUL = enum.auto()
    DIV = enum.auto()
    REPLACE = enum.auto()
    OCT = enum.auto()
    BKSP = enum.auto()


class Button(NamedTuple):
    op: Op
    n: int = 0
    m: int = 0

    @classmethod
    def from_str(cls, input: str) -> Self:
        assert input.startswith("[") and input.endswith("]")  # Sanity check
        input = input.removeprefix("[").removesuffix("]")

        if input == "oct":
            return cls(Op.OCT)
        if input == "bksp":
            return cls(Op.BKSP)
        if input[0] == "*":
            return cls(Op.MUL, int(input[1:]))
        if input[0] == "/":
            return cls(Op.DIV, int(input[1:]))
        if input[1:3] == "->":
            return cls(Op.REPLACE, int(input[:1]), int(input[3:]))
        return cls(Op.APPEND, int(input))

    def apply(self, n: int) -> int:
        match self.op:
            case Op.APPEND:
                return n * 10 + self.n
            case Op.MUL:
                return n * self.n
            case Op.DIV:
                return n // self.n
            case Op.REPLACE:
                return int(str(n).replace(str(self.n), str(self.m)))
            case Op.OCT:
                return int(oct(n)[2:])
            case Op.BKSP:
                return n // 10


def solve(input: str) -> int:
    def parse(input: str) -> list[Button]:
        return [Button.from_str(b) for b in input.split()]

    def apply_buttons(numbers: set[int], buttons: list[Button]) -> set[int]:
        return {b.apply(n) for n in numbers for b in buttons}

    def remove_invalid(numbers: set[int]) -> set[int]:
        return {n for n in numbers if n < 10000}

    buttons = parse(input)
    current = {0}
    reachable = current
    while True:
        current = apply_buttons(current, buttons)
        current = remove_invalid(current)
        if current <= reachable:
            break
        reachable |= current
    return sum(reachable)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
