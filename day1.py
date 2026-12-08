from collections import Counter
from fileinput import input
from math import prod


def solve(text):
    counts = Counter(map(int, text.split()))
    ranked_ids = sorted(counts, key=counts.get)
    return prod(ranked_ids[-3:]), prod(ranked_ids[:3])


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
