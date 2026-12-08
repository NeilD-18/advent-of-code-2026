from fileinput import input


def shortest_period(barcode):
    known_positions = [(index, color) for index, color in enumerate(barcode) if color != "?"]
    for period in range(1, len(barcode)):
        instructions = [None] * period
        for index, color in known_positions:
            slot = index % period
            previous = instructions[slot]
            if previous is not None and previous != color:
                break
            instructions[slot] = color
        else:
            return period
    return len(barcode)


def solve(text):
    barcodes = text.split()
    return sum(map(shortest_period, barcodes)), shortest_period("".join(barcodes))


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
