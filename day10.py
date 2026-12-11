from collections import deque
from fileinput import input
from heapq import heappop, heappush
from math import inf, prod


DIRECTIONS = ((-1, 0), (1, 0), (0, -1), (0, 1))


def shelter_distances(shelter, moves):
    distance = {shelter: 0}
    pending = deque([shelter])
    while pending:
        tile = pending.popleft()
        for move in moves:
            neighbor = move[tile]
            if neighbor not in distance:
                distance[neighbor] = distance[tile] + 1
                pending.append(neighbor)
    return distance


def read_region(region):
    tiles = [
        ((row, column), tile)
        for row, line in enumerate(region.splitlines())
        for column, tile in enumerate(line)
        if tile != "#"
    ]
    tile_ids = {point: index for index, (point, _) in enumerate(tiles)}
    starts = {index for index, (_, tile) in enumerate(tiles) if tile == "@"}
    shelters = [index for index, (_, tile) in enumerate(tiles) if tile == "S"]
    moves = [
        tuple(
            tile_ids.get((row + dr, column + dc), index)
            for index, ((row, column), _) in enumerate(tiles)
        )
        for dr, dc in DIRECTIONS
    ]
    distance = {}
    # Each robot and its shelter share a compartment with no other robots.
    for shelter in shelters:
        compartment = shelter_distances(shelter, moves)
        if distance.keys() & compartment.keys() or len(starts & compartment.keys()) != 1:
            raise ValueError("Expected one robot and one shelter in each compartment")
        distance.update(compartment)
    if not starts <= distance.keys():
        raise ValueError("A robot has no reachable shelter")
    return tuple(sorted(starts)), moves, distance


def broadcast_steps(starts, moves, distance):
    remaining = max(distance[tile] for tile in starts)
    frontier = [(remaining, remaining, starts)]
    best_steps = {starts: 0}
    while frontier:
        estimated_total, remaining, positions = heappop(frontier)
        steps = estimated_total - remaining
        if steps != best_steps[positions]:
            continue
        if remaining == 0:
            return steps

        for move in moves:
            destination = tuple(move[tile] for tile in positions)
            next_steps = steps + 1
            if next_steps >= best_steps.get(destination, inf):
                continue
            best_steps[destination] = next_steps
            # A broadcast step can move each robot at most one tile.
            remaining = max(distance[tile] for tile in destination)
            heappush(frontier, (next_steps + remaining, remaining, destination))
    raise ValueError("The robots cannot all reach shelter")


def solve(text):
    individual = []
    broadcast = []
    for region in text.strip().split("\n\n"):
        starts, moves, distance = read_region(region)
        individual.append(sum(distance[tile] for tile in starts))
        broadcast.append(broadcast_steps(starts, moves, distance))
    return prod(individual), prod(broadcast)


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
