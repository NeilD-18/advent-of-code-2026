from collections import deque
from fileinput import input


NORTH, SOUTH, WEST, EAST = (-1, 0), (1, 0), (0, -1), (0, 1)
DIRECTIONS = NORTH, SOUTH, WEST, EAST
SHAPES = {
    "|": (NORTH, SOUTH),
    "-": (WEST, EAST),
    "F": (SOUTH, EAST),
    "7": (SOUTH, WEST),
    "L": (NORTH, EAST),
    "J": (NORTH, WEST),
}
PRINT_TIMES = dict(zip(SHAPES, (2, 3, 5, 7, 11, 13)))
TIME_BY_SHAPE = {frozenset(SHAPES[tile]): time for tile, time in PRINT_TIMES.items()}


def wire(left, right):
    return (left, right) if left < right else (right, left)


class TracePaths:
    def __init__(self, cells):
        self.parent = {cell: cell for cell in cells}
        self.groups = {cell: (1, cell, cell) for cell in cells}

    def root(self, cell):
        while self.parent[cell] != cell:
            self.parent[cell] = self.parent[self.parent[cell]]
            cell = self.parent[cell]
        return cell

    def join(self, left, right):
        left_root, right_root = self.root(left), self.root(right)
        left_size, start, end = self.groups[left_root]
        if left_root == right_root:
            if left_size != len(self.parent):
                raise ValueError("The trace closes before reaching every tile")
            return None

        right_size, other_start, other_end = self.groups[right_root]
        left_end = end if start == left else start
        right_end = other_end if other_start == right else other_start
        if left_size < right_size:
            left_root, right_root = right_root, left_root
        self.parent[right_root] = left_root
        self.groups[left_root] = (left_size + right_size, left_end, right_end)
        del self.groups[right_root]

        # An edge between these endpoints would close the path into a separate loop.
        if 2 < left_size + right_size < len(self.parent):
            return wire(left_end, right_end)
        return None

    def copy(self):
        paths = TracePaths(())
        paths.parent = self.parent.copy()
        paths.groups = self.groups.copy()
        return paths


def degree_constraints(links, states):
    needed = 2
    undecided = []
    for edge in links:
        state = states[edge]
        if state is None:
            undecided.append(edge)
        elif state:
            needed -= 1
    if not 0 <= needed <= len(undecided):
        raise ValueError("A trace must have exactly two connections")
    if needed == 0 or needed == len(undecided):
        return [(edge, needed > 0) for edge in undecided]
    return []


def propagate(links_by_cell, states, decisions, paths=None):
    pending = deque(decisions)
    while pending:
        edge, connected = pending.popleft()
        current = states[edge]
        if current is not None:
            if current != connected:
                raise ValueError("Conflicting trace connections")
            continue

        states[edge] = connected
        left, right = edge
        if connected and paths is not None:
            closing_edge = paths.join(left, right)
            if closing_edge in states:
                pending.append((closing_edge, False))
        pending.extend(degree_constraints(links_by_cell[left], states))
        pending.extend(degree_constraints(links_by_cell[right], states))


def complete_loop(links_by_cell, partial):
    paths = TracePaths(links_by_cell)
    decisions = [(edge, connected) for edge, connected in partial.items() if connected is not None]
    unknown = dict.fromkeys(partial)
    branches = [(unknown, paths, decisions)]
    while branches:
        states, paths, decisions = branches.pop()
        try:
            propagate(links_by_cell, states, decisions, paths)
        except ValueError:
            continue

        edge = next((edge for edge, state in states.items() if state is None), None)
        if edge is None:
            return states
        branches.append((states.copy(), paths.copy(), [(edge, False)]))
        branches.append((states, paths, [(edge, True)]))
    raise ValueError("No single circuit fits the board")


def print_time(links_by_cell, states):
    total = 0
    for (row, column), links in links_by_cell.items():
        cell = row, column
        directions = set()
        for edge in links:
            if states[edge]:
                left, right = edge
                other_row, other_column = right if left == cell else left
                directions.add((other_row - row, other_column - column))
        total += TIME_BY_SHAPE.get(frozenset(directions), 0) * (1 + row + 1000 * column)
    return total


def solve(text):
    cells = {
        (row, column): tile
        for row, line in enumerate(text.splitlines())
        for column, tile in enumerate(line)
        if tile != "#"
    }
    links_by_cell = {}
    given = []
    for (row, column), tile in cells.items():
        cell = row, column
        links = []
        for direction in DIRECTIONS:
            dr, dc = direction
            neighbor = row + dr, column + dc
            if neighbor in cells:
                edge = wire(cell, neighbor)
                links.append(edge)
                if tile != ".":
                    given.append((edge, direction in SHAPES[tile]))
        links_by_cell[cell] = links

    partial = {edge: None for links in links_by_cell.values() for edge in links}
    for links in links_by_cell.values():
        given.extend(degree_constraints(links, partial))
    propagate(links_by_cell, partial, given)
    finished = complete_loop(links_by_cell, partial)
    return print_time(links_by_cell, partial), print_time(links_by_cell, finished)


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
