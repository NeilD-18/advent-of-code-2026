from fileinput import input
from math import isqrt


START_SHIFT = 100_000_000_000_000


def letter_at(seed, index):
    while index >= len(seed):
        # Step n appends n letters, so block boundaries are triangular numbers.
        after_seed = index - len(seed)
        step = (isqrt(8 * after_seed + 1) + 1) // 2
        block_start = step * (step - 1) // 2
        offset = after_seed - block_start
        index = 2 * step - 2 - offset
    return seed[index]


def password(seed, start, length):
    return "".join(letter_at(seed, index) for index in range(start, start + length))


def solve(text):
    fields = dict(line.split(": ", 1) for line in text.strip().splitlines())
    seed = fields["Seed"]
    start = int(fields["Password start"]) - 1
    length = int(fields["Password length"])
    return password(seed, start, length), password(seed, start + START_SHIFT, length)


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
