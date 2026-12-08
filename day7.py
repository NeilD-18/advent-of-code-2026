from collections import Counter
from fileinput import input
from fractions import Fraction


def read_equation(line):
    location, rule = line.split(" is ")
    terms = [(location, 1)]
    if rule.startswith("at "):
        coordinates = rule.removeprefix("at ")
    elif rule.startswith("between "):
        first, second = rule.removeprefix("between ").split(" and ")
        terms = [(location, 2), (first, -1), (second, -1)]
        coordinates = "0,0"
    else:
        coordinates, reference = rule.split(" from ")
        terms.append((reference, -1))

    coefficients = Counter()
    for name, value in terms:
        coefficients[name] += value
    row = {name: Fraction(value) for name, value in coefficients.items() if value}
    x, y = map(Fraction, coordinates.split(","))
    return row, x, y


def find_location(equations, target):
    pivots = {}
    for coefficients, x, y in equations:
        row = coefficients.copy()
        while row:
            # Put the target last so its pivot row contains only the target.
            pivot = min(row, key=lambda name: (name == target, name))
            if pivot == target:
                return x / row[pivot], y / row[pivot]
            if pivot not in pivots:
                pivots[pivot] = row, x, y
                break

            known_row, known_x, known_y = pivots[pivot]
            factor = row[pivot] / known_row[pivot]
            for name, value in known_row.items():
                remaining = row.get(name, 0) - factor * value
                if remaining:
                    row[name] = remaining
                else:
                    row.pop(name, None)
            x -= factor * known_x
            y -= factor * known_y
    raise ValueError(f"The instructions do not determine {target}")


def solve(text):
    equations = [read_equation(line) for line in text.splitlines() if line.strip()]
    shovel_x, shovel_y = find_location(equations, "SHOVEL")
    target_x, target_y = find_location(equations, "X")
    return f"{shovel_x},{shovel_y}", f"{target_x},{target_y}"


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
