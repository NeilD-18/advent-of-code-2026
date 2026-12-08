import re
from collections import deque
from fileinput import input


def press(value, button):
    if button == "oct":
        return int(format(value, "o"))
    if button == "bksp":
        return value // 10
    if button.startswith("*"):
        return value * int(button[1:])
    if button.startswith("/"):
        return value // int(button[1:])
    if "->" in button:
        old, new = button.split("->")
        return int(str(value).replace(old, new))
    return int(f"{value}{button}")


def sum_reachable(buttons, max_presses=None, max_value=None):
    seen = {0}
    queue = deque([(0, 0)])
    while queue:
        value, presses = queue.popleft()
        if presses == max_presses:
            continue
        for button in buttons:
            result = press(value, button)
            if max_value is not None and result > max_value:
                continue
            if result not in seen:
                seen.add(result)
                queue.append((result, presses + 1))
    return sum(seen)


def solve(text):
    buttons = re.findall(r"\[([^\]]+)\]", text)
    return sum_reachable(buttons, max_presses=3), sum_reachable(buttons, max_value=9999)


if __name__ == "__main__":
    print(*solve("".join(input())), sep="\n")
