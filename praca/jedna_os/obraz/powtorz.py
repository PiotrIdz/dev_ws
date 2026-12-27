"""Wyznaczenie całych par do jednorazowego powtórzenia technicznego."""
import sys
from pathlib import Path
from analiza import read

ORDER = ['AB','AB','BA','BA','AB','AB']


def complete(base):
    return not (base['zdjecia_luki'] or base['odbior_luki'])


def repeat(folder):
    for block, order in enumerate(ORDER):
        pair = [str(block)+v for v in order]
        results = [read(folder/trial)[0] for trial in pair]
        if not all(map(complete, results)):
            yield from pair


if __name__ == '__main__':
    print(*repeat(Path(sys.argv[1])))
