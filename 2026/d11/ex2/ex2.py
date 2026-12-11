#!/usr/bin/env python

import enum
import sys
from typing import Literal, NamedTuple, Self

# Big enough  to be considered "infinite"
INF = 2**64


class Range(NamedTuple):
    start: int
    end: int

    def is_valid(self) -> bool:
        return self.start <= self.end

    def contains(self, point: int) -> bool:
        return self.start <= point <= self.end


class Op(enum.StrEnum):
    ADD = "+"
    SUB = "-"


class Cmp(enum.StrEnum):
    GT = ">"
    LT = "<"


type Operand = Literal["acc"] | int


class Always:
    def true_false(self, r: Range) -> tuple[Range, None]:
        return r, None


class Condition(NamedTuple):
    cmp: Cmp
    to: int

    def true_false(self, r: Range) -> tuple[Range | None, Range | None]:
        if self.cmp == Cmp.GT:
            valid = Range(self.to + 1, INF)
            invalid = Range(-INF, self.to)
        else:
            valid = Range(-INF, self.to - 1)
            invalid = Range(self.to, INF)
        true = Range(max(valid.start, r.start), min(valid.end, r.end))
        false = Range(max(invalid.start, r.start), min(invalid.end, r.end))
        return (true if true.is_valid() else None, false if false.is_valid() else None)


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

    def inverse(self, ranges: list[Range]) -> list[Range]:
        def unapply(r: Range) -> Range:
            operands = (r if n == "acc" else Range(n, n) for n in self.operands)
            if self.op == Op.ADD:
                return Range(*(lhs - rhs for lhs, rhs in zip(*operands)))
            if self.op == Op.SUB:
                if self.operands[0] == "acc":
                    n = self.operands[1]
                    assert isinstance(n, int)  # Sanity check
                    return Range(r.start + n, r.end + n)
                else:
                    n = self.operands[0]
                    assert isinstance(n, int)  # Sanity check
                    return Range(n - r.end, n - r.start)
            assert False  # Sanity check

        res: list[Range] = []
        for r in ranges:
            valid, _ = self.condition.true_false(unapply(r))
            _, invalid = self.condition.true_false(r)
            if valid is not None:
                res.append(valid)
            if invalid is not None:
                res.append(invalid)
        return res


def solve(input: str) -> int:
    def parse(input: str) -> list[Instruction]:
        return [Instruction.from_str(region) for region in input.splitlines()]

    def merge_overlaps(ranges: list[Range]) -> list[Range]:
        # Sort ranges by start, then merge overlapping ones
        ranges = sorted(ranges)
        res = [ranges[0]]
        for interval in ranges[1:]:
            # `+ 1` to merge [0, 2] and [2, 5]
            if interval.start <= (res[-1].end + 1):
                res[-1] = Range(res[-1].start, max(interval.end, res[-1].end))
            else:
                res.append(interval)
        return res

    def inverse(program: list[Instruction], target: int) -> list[Range]:
        res = [Range(target, target)]
        for instr in reversed(program):
            res = merge_overlaps(instr.inverse(res))
        return res

    program = parse(input)
    ranges = inverse(program, 2026)
    return sum(r.end - r.start + 1 for r in ranges)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
