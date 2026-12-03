from collections import Counter
from pathlib import Path

import aoc_util

TEST_CASES = (
    ('obbvb', 16),
    ('roygbv', 11),
    ('vbgyor', 30),
    ('vvvvvv', 35)
)

TWO_TEST_CASES = (
    ('rybryb', 32),
    ('vrvbvg', 33),
    ('groovyyoyo', 55),
    ('roygbvroygbvroygbv', 103)
)

ORDER = 'roygbv'


def part_one(data, debug=False):
    current = 0
    distance = 0
    for waypoint in data.strip():
        way = ORDER.index(waypoint)
        travel = (way - current) % 6
        if travel == 0:
            travel = 6
        distance += travel
        current = way
    return distance


def part_one_test():
    for program, distance in TEST_CASES:
        print(program, part_one(program), '=', distance)


def part_two(data, debug=False):
    current = 'r'
    distance = 0
    program = Counter(data)
    while program:
        if current in program:
            distance += 6 * program.pop(current)
        for i in range(5, 0, -1):
            cur_loc = ORDER.index(current)
            destination = ORDER[(cur_loc + i) % 6]
            if destination in program:
                break
        else:
            return distance
        distance += i
        program[destination] -= 1
        current = destination


def part_two_test():
    for program, distance in TWO_TEST_CASES:
        print(program, part_two(program), '=', distance)


if __name__ == '__main__':
    import time
    day = Path(__file__).name[7:9]
    input_file = aoc_util.get_input_file(day)
    with input_file.open() as f:
        DATA = f.read()

    print('Starting:', time.ctime())
    for fn, kwargs in (
        (part_one_test, {}),
        (part_one, {'data': DATA}),
        (part_two_test, {}),
        (part_two, {'data': DATA}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
