#!/usr/bin/env python

import enum
import sys
from typing import Literal, NamedTuple, Self


class Op(enum.StrEnum):
    ADD = "+"
    SUB = "-"

    def apply(self, lhs: int, rhs: int) -> int:
        match self:
            case Op.ADD:
                return lhs + rhs
            case Op.SUB:
                return lhs - rhs


class Cmp(enum.StrEnum):
    GT = ">"
    LT = "<"

    def apply(self, lhs: int, rhs: int) -> bool:
        match self:
            case Cmp.GT:
                return lhs > rhs
            case Cmp.LT:
                return lhs < rhs


type Operand = Literal["acc"] | int


class Always:
    def apply(self, acc: int) -> bool:
        return True


class Condition(NamedTuple):
    cmp: Cmp
    to: int

    def apply(self, acc: int) -> bool:
        return self.cmp.apply(acc, self.to)


class Instruction(NamedTuple):
    op: Op
    operands: tuple[Operand, Operand]
    condition: Condition | Always

    @classmethod
    def from_str(cls, input: str) -> Self:
        tokens = input.split()
        assert tokens[0:2] == ["acc", "="]  # Sanity check
        to_operand = lambda n: n if n == "acc" else int(n)
        op = Op(tokens[3])
        operands = (to_operand(tokens[2]), to_operand(tokens[4]))
        condition: Condition | Always
        if len(tokens) > 5:
            assert tokens[5] == "if"  # Sanity check
            assert tokens[6] == "acc"  # Sanity check
            condition = Condition(Cmp(tokens[7]), int(tokens[8]))
        else:
            condition = Always()
        return cls(op, operands, condition)

    def apply(self, acc: int) -> int:
        if not self.condition.apply(acc):
            return acc
        operands = (acc if n == "acc" else n for n in self.operands)
        return self.op.apply(*operands)


def solve(input: str) -> int:
    def parse(input: str) -> list[Instruction]:
        return [Instruction.from_str(region) for region in input.splitlines()]

    def run(program: list[Instruction], acc: int) -> int:
        for instr in program:
            acc = instr.apply(acc)
        return acc

    program = parse(input)
    return run(program, 2026)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
