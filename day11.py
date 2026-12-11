from dataclasses import dataclass
from fileinput import input


PI_ITEM = 2026


@dataclass(frozen=True)
class Instruction:
    offset: int
    reflects: bool
    comparison: str = ""
    threshold: int = 0

    def apply(self, value):
        if self.comparison == "<" and value >= self.threshold:
            return value
        if self.comparison == ">" and value <= self.threshold:
            return value
        return self.offset - value if self.reflects else value + self.offset

    def predecessors(self, low, high):
        if self.reflects:
            before_low, before_high = self.offset - high, self.offset - low
        else:
            before_low, before_high = low - self.offset, high - self.offset

        # The condition is evaluated before the operation. Skipped values keep their range.
        if self.comparison == "<":
            yield before_low, min(before_high, self.threshold - 1)
            yield max(low, self.threshold), high
        elif self.comparison == ">":
            yield max(before_low, self.threshold + 1), before_high
            yield low, min(high, self.threshold)
        else:
            yield before_low, before_high


def read_instruction(line):
    operation, separator, condition = line.partition(" if ")
    left, _, right = operation.removeprefix("acc = ").split()
    reflects = right == "acc"
    offset = int(left if reflects else right)
    if separator:
        _, comparison, threshold = condition.split()
        return Instruction(offset, reflects, comparison, int(threshold))
    return Instruction(offset, reflects)


def merge_ranges(ranges):
    merged = []
    for low, high in sorted(ranges):
        if low > high:
            continue
        if merged and low <= merged[-1][1] + 1:
            previous_low, previous_high = merged[-1]
            merged[-1] = previous_low, max(previous_high, high)
        else:
            merged.append((low, high))
    return merged


def run(program, item):
    for instruction in program:
        item = instruction.apply(item)
    return item


def count_items_at(program, location):
    ranges = [(location, location)]
    for instruction in reversed(program):
        ranges = merge_ranges(
            prior
            for low, high in ranges
            for prior in instruction.predecessors(low, high)
        )
    return sum(high - low + 1 for low, high in ranges)


def solve(text):
    program = [read_instruction(line) for line in text.splitlines() if line.strip()]
    return run(program, PI_ITEM), count_items_at(program, PI_ITEM)


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
