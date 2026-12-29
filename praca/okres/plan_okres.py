"""Plan bloku. Okres i minimalny wiek w milisekundach."""
from random import Random


def plan(block):
    if block not in (1, 2, 3):
        raise ValueError(block)
    rows = [(period, age) for period in (1700, 1800, 1900) for age in (0, 200)]
    Random(2100 + block).shuffle(rows)
    return rows
