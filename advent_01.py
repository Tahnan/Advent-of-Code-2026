import collections
from pathlib import Path

import aoc_util

TEST_CASE = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
""".strip()


def parse_data(data):
    return [int(x) for x in data.split()]


def part_one(data=TEST_CASE, debug=False):
    data = parse_data(data)
    common = collections.Counter(data)
    (a, _), (b, _), (c, _) = common.most_common(3)
    return a * b * c


def part_two(data=TEST_CASE, debug=False):
    data = parse_data(data)
    common = collections.Counter(data)
    (a, _), (b, _), (c, _) = common.most_common()[-3:]
    return a * b * c


if __name__ == '__main__':
    import time
    day = Path(__file__).name[7:9]
    input_file = aoc_util.get_input_file(day)
    with input_file.open() as f:
        DATA = f.read()

    print('Starting:', time.ctime())
    for fn, kwargs in (
        (part_one, {}),
        (part_one, {'data': DATA}),
        (part_two, {}),
        (part_two, {'data': DATA}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
