from fileinput import input


def solve(text):
    rows = [
        [x for x, cell in enumerate(row) if cell == "#"]
        for row in text.splitlines()
    ]
    trees = {(x, y) for y, row in enumerate(rows) for x in row}
    aligned = 0
    total = 0
    for top_y, row in enumerate(rows):
        for left_x in row:
            for right_y in range(top_y, len(rows)):
                dy = right_y - top_y
                for right_x in rows[right_y]:
                    dx = right_x - left_x
                    if dx <= 0:
                        continue
                    # A square has exactly one oriented edge with dx > 0 and dy >= 0.
                    left_corner = (left_x - dy, top_y + dx)
                    right_corner = (right_x - dy, right_y + dx)
                    if left_corner in trees and right_corner in trees:
                        total += 1
                        aligned += dy == 0
    return aligned, total


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
