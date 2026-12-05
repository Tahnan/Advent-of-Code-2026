from functools import partial
from pathlib import Path

import aoc_util

TEST_CASE = """
[9] [*9] [/2] [1->9] [oct] [bksp]
""".strip()

# Replace this if there's a different test case for part 2
TEST_CASE_2 = TEST_CASE


def bksp(n):
    return n // 10


def oct_button(n):
    return int(oct(n)[2:])


def arrow(a, b, n):
    return int(str(n).replace(a, b))


def div(a, n):
    return n // a


def mul(a, n):
    return n * a


def append(a, n):
    return 10 * n + a


def parse_data(data):
    keys = data.split()
    functions = []
    for key in keys:
        if key == '[oct]':
            functions.append(oct_button)
        elif key == '[bksp]':
            functions.append(bksp)
        elif '->' in key:
            a, b = key.strip('[]').split('->')
            functions.append(partial(arrow, a, b))
        elif '/' in key:
            num = int(key.strip('[/]'))
            functions.append(partial(div, num))
        elif '*' in key:
            num = int(key.strip('[*]'))
            functions.append(partial(mul, num))
        else:
            num = int(key.strip('[]'))
            functions.append(partial(append, num))
    return functions


def part_one(data=TEST_CASE, debug=False):
    buttons = parse_data(data)
    if debug:
        for button in buttons:
            print(button, button(10))
    reached = set()
    for one in buttons:
        for two in buttons:
            for three in buttons:
                reached.add(one(two(three(0))))
    return sum(reached)


def part_two(data=TEST_CASE_2, debug=False):
    buttons = parse_data(data)
    reachable = {0}
    last_reached = {0}
    while last_reached:
        newly_reached = set()
        for button in buttons:
            for n in last_reached:
                effect = button(n)
                if effect < 10000:
                    newly_reached.add(effect)
        newly_reached -= reachable
        reachable.update(newly_reached)
        last_reached = newly_reached
        if debug:
            print(sum(reachable), len(newly_reached))
    return sum(reachable)


if __name__ == '__main__':
    import time
    day = Path(__file__).name[7:9]
    input_file = aoc_util.get_input_file(day)
    with input_file.open() as f:
        DATA = f.read()

    print('Starting:', time.ctime())
    for fn, kwargs in (
        (part_one, {'debug': True}),
        (part_one, {'data': DATA}),
        (part_two, {'debug': True}),
        (part_two, {'data': DATA}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
