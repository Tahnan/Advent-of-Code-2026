from pathlib import Path

import aoc_util

TEST_CASE = """
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
""".strip()

TEST_CASE_2 = """rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""

def parse_data(data):
    # pre-defined in case it's needed
    return data.strip().splitlines()


def find_instructions(barcode, debug=False):
    for i in range(1, len(barcode) + 1):
        buckets = {j: set() for j in range(i)}
        for pos, color in enumerate(barcode):
            if color == '?':
                continue
            bucket = buckets[pos % i]
            bucket.add(color)
            if len(bucket) > 1:
                break
        else:
            return i
    raise ValueError("Somehow no length found?")


def part_one(data=TEST_CASE, debug=False):
    data = parse_data(data)
    total = 0
    for line in data:
        total += find_instructions(line, debug=debug)
    return total


def part_two(data=TEST_CASE, debug=False):
    data = ''.join(parse_data(data))
    return find_instructions(data, debug=debug)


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
        (part_two, {'data': TEST_CASE_2}),
        (part_two, {'data': DATA}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
