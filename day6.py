from collections import defaultdict, deque
from fileinput import input
from itertools import product
from math import isqrt


ANCHORS = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
TARGET_LIGHT = 2026


def read_wiring(text):
    wiring = defaultdict(set)
    for line in text.split():
        source, destinations = line.split("-")
        light = int(source)
        for neighbor in map(int, destinations.split(",")):
            wiring[light].add(neighbor)
            wiring[neighbor].add(light)
    return wiring


def distances(wiring, start):
    distance = {start: 0}
    pending = deque([start])
    while pending:
        light = pending.popleft()
        for neighbor in wiring[light]:
            if neighbor not in distance:
                distance[neighbor] = distance[light] + 1
                pending.append(neighbor)
    return distance


def lay_out_grid(wiring):
    edge = isqrt(len(wiring)) - 1
    corners = [light for light, neighbors in wiring.items() if len(neighbors) == 2]
    from_origin = distances(wiring, corners[0])
    adjacent_corner = next(light for light in corners if from_origin[light] == edge)
    from_adjacent = distances(wiring, adjacent_corner)

    positions = {}
    for light, distance in from_origin.items():
        # Distances from the two corners are x + y and edge - x + y.
        x = (distance - from_adjacent[light] + edge) // 2
        positions[light] = (x, distance - x)
    return positions


def locate_light(positions, anchors, target):
    reference = next(iter(anchors))
    grid_x, grid_y = positions[reference]
    actual_x, actual_y = anchors[reference]

    for swap_axes, x_sign, y_sign in product((False, True), (-1, 1), (-1, 1)):
        def transform(light):
            x, y = positions[light]
            dx, dy = x - grid_x, y - grid_y
            if swap_axes:
                dx, dy = dy, dx
            return actual_x + x_sign * dx, actual_y + y_sign * dy

        if all(transform(light) == point for light, point in anchors.items()):
            return transform(target)
    raise ValueError("The grid does not match the anchor positions")


def center_light(positions):
    middle = isqrt(len(positions)) // 2
    return next(light for light, point in positions.items() if point == (middle, middle))


def solve(text):
    positions = lay_out_grid(read_wiring(text))
    x, y = locate_light(positions, ANCHORS, TARGET_LIGHT)
    return center_light(positions), f"{x},{y}"


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
