import re
from fileinput import input
from heapq import heappop, heappush
from math import inf


DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def border_distances(graph, size):
    border = {point for point in graph if 0 in point or size - 1 in point}
    routes = {}
    for start in border:
        distances = {start: 0}
        pending = [(0, start)]
        exits = {}
        while pending:
            steps, point = heappop(pending)
            if steps != distances[point]:
                continue
            if point in border and point != start:
                exits[point] = steps
            for neighbor, cost in graph[point]:
                total = steps + cost
                if total < distances.get(neighbor, inf):
                    distances[neighbor] = total
                    heappush(pending, (total, neighbor))
        if exits:
            routes[start] = exits
    return routes


def mundane_graph(plan):
    floor = {
        (row, col)
        for row, line in enumerate(plan)
        for col, tile in enumerate(line)
        if tile == "."
    }
    graph = {}
    for row, col in floor:
        neighbors = []
        for dr, dc in DIRECTIONS:
            point = row + dr, col + dc
            if point in floor:
                neighbors.append((point, 1))
        graph[row, col] = neighbors
    return graph


def recursive_graph(plan, child_routes, child_size):
    graph = {}
    for room_row, line in enumerate(plan):
        for room_col, name in enumerate(line):
            top = room_row * child_size
            left = room_col * child_size
            for (row, col), exits in child_routes[name].items():
                graph[top + row, left + col] = [
                    ((top + exit_row, left + exit_col), steps)
                    for (exit_row, exit_col), steps in exits.items()
                ]

    # Only adjacent doorways on opposite sides of a room boundary get a new edge.
    for row, col in graph:
        for dr, dc in ((1, 0), (0, 1)):
            neighbor = row + dr, col + dc
            crosses_boundary = (neighbor[0] % child_size == 0 if dr
                                else neighbor[1] % child_size == 0)
            if crosses_boundary and neighbor in graph:
                graph[row, col].append((neighbor, 1))
                graph[neighbor].append(((row, col), 1))
    return graph


def solve(text, expansions=8):
    rooms = re.split(r'Room "(.)":\s*', text.strip())
    recursive = {}
    mundane = {}
    for name, description in zip(rooms[1::2], rooms[2::2]):
        template, floorplan = re.split(r"\n\s*\n", description.strip())
        recursive[name] = template.splitlines()
        mundane[name] = floorplan.splitlines()

    size = len(mundane["T"])
    routes = {
        name: border_distances(mundane_graph(plan), size)
        for name, plan in mundane.items()
    }
    # The initial recursive room T adds a level before the eight expansions.
    for _ in range(expansions + 1):
        expanded_size = size * len(recursive["T"])
        routes = {
            name: border_distances(recursive_graph(plan, routes, size), expanded_size)
            for name, plan in recursive.items()
        }
        size = expanded_size

    return min(
        steps
        for (_, start_col), exits in routes["T"].items()
        if start_col == 0
        for (_, exit_col), steps in exits.items()
        if exit_col == size - 1
    )


if __name__ == "__main__":
    print(solve("".join(input())))
