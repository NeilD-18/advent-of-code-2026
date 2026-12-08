from fileinput import input


COLORS = "roygbv"


def travel_distance(program):
    distance = 0
    current = 0
    for color in program:
        destination = COLORS.index(color)
        steps = (destination - current) % len(COLORS)
        distance += steps or len(COLORS)
        current = destination
    return distance


def solve(text):
    program = text.strip()
    farthest_first = "r" + COLORS[:0:-1]
    reordered = sorted(program, key=farthest_first.index)
    return travel_distance(program), travel_distance(reordered)


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
