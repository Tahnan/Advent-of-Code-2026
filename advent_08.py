import math
from pathlib import Path

import aoc_util

TEST_CASE = """
Seed: abcde
Password start: 60
Password length: 8
""".strip()

# Replace this if there's a different test case for part 2
TEST_CASE_2 = TEST_CASE


def parse_data(data):
    seed = None
    parameters = {}
    for line in data.splitlines():
        if line.startswith('Seed:'):
            seed = line.split()[-1]
        elif line.startswith('Password start:'):
            parameters['start'] = int(line.split()[-1])
        elif line.startswith('Password length:'):
            parameters['length'] = int(line.split()[-1])
        else:
            raise ValueError(f'Unparseable: {line}')
    return seed, parameters


def brute_force(data):
    # The brute force approach that I used in part one, even though it was
    # obvious it wasn't going to work for part two
    seed, parameters = parse_data(data)
    start = parameters['start']
    length = parameters['length']
    n = 1
    while len(seed) < start + length:
        seed += seed[n - 1:2 * n - 1][::-1]
        n += 1
    return seed[start - 1:start - 1 + length]


def detriangle(x):
    # The largest triangular number greater than x.  If n(n + 1)/2 > x, then
    # n ^ 2 + n - 2x > 0, and now we just apply the quadratic equation.
    return math.ceil((((8 * x + 1) ** .5) - 1) / 2)


def step_and_nth(x):
    """
    Given a position n, return its step and its position in that step.  (For
    math reasons, step is counted from 1; nth is counted from 0.)

    Because we add 1, 2, 3, 4, 5..., the Nth step makes the post-seed string
    triangle(N) characters long.  To reverse this, we want to know the N such
    that triangle(N - 1) < x <= triangle(N).  To get the position, we subtract
    x from N -- because of the reversal, the first letter appended is the Nth
    letter after position N, and the last letter appended is the Nth letter.

    For example: step_and_nth(16) = (6, 5), i.e. the 16th letter appended is
    part of step 6 (which adds letters 16 to 21); it's the fifth letter from
    the original string (because it's the 0th letter in the 16-to-21 range).
    step_and_nth(21) = (6, 0): the last letter appended in step 6 is the 0th
    letter read from the string (startig at 6).
    """
    step = detriangle(x)
    triangle = (step * (step + 1)) // 2
    nth = triangle - x  # again, because it's reversed
    return step, nth


def get_nth_character(n, seed):
    """
    Given a position n and the initial seed, find its character.
    """
    # If n is within the seed, it's easy to find.
    if n < len(seed):
        return seed[n]

    # Otherwise, subtract the length of the seed to get its post-seed position
    # (and add 1 because the steps are indexed from 1).  Find the step and nth
    # letter of that step--for instance, step_and_nth returns (6, 5) for n = 21.
    # That means it was appended to the string by reading the 11th character
    # (minus one, to correct for the 0-indexing of the steps).  Recurse.
    post_seed_position = n - len(seed) + 1
    step, nth = step_and_nth(post_seed_position)
    return get_nth_character(step + nth - 1, seed)


def nth_test():
    # Test used during solving, to print out the string from the example
    seed = 'abcde'
    return ''.join(get_nth_character(n, seed) for n in range(68))


def part_one(data=TEST_CASE, debug=False):
    # Naturally, this was originally brute_force(); it serves as a very useful
    # test of the part-two algorithm
    seed, parameters = parse_data(data)
    start = parameters['start']
    length = parameters['length']
    return ''.join(get_nth_character(start + i - 1, seed) for i in range(length))


def part_two(data=TEST_CASE_2, debug=False):
    # Just like part one.  Only much bigger.
    seed, parameters = parse_data(data)
    start = parameters['start'] + 100000000000000
    length = parameters['length']
    return ''.join(get_nth_character(start + i - 1, seed) for i in range(length))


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
