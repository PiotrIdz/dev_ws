"""Jedna para serii głównej. Python 3, bez ROS i bibliotek dodatkowych."""
import csv
import gzip
from math import hypot
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / 'faza' / 'seria_01'
MS = 1_000_000


def rows(name, trial):
    path = DATA / name
    with (gzip.open(path, 'rt') if name.endswith('.gz') else path.open()) as f:
        return [r for r in csv.DictReader(f) if int(r['proba']) == trial]


def distance(row):
    return hypot(float(row['du']), float(row['dv']))


def episode(frames, t0):
    """Zwróć początek pobytu, pierwsze możliwe potwierdzenie i liczbę obrazów."""
    first = previous = None
    count = 0
    for frame in frames:
        t = int(frame['ns']) - t0
        if not 0 <= t <= 12000 * MS:
            continue
        if previous is not None and 30 * (t - previous) > 2_000 * MS:
            first = None
        previous = t
        if not distance(frame) <= 4:
            first = None
            continue
        if first is None:
            first, count = t, 0
        count += 1
        if t - first >= 1800 * MS:
            return first, t, count
    raise ValueError('Brak potwierdzenia w ciągu 12 s')


def example(trial):
    decisions = rows('decyzje_1.csv', trial)
    frames = rows('obrazy_1.csv.gz', trial)
    t0 = int(decisions[0]['ns'])
    d = decisions[1]
    td, ti = int(d['ns']), int(d['obraz_ns'])
    before = max(i for i, f in enumerate(frames) if int(f['ns']) <= td)
    print(f"\nBlok 1, próba {trial}, minimum wieku {d['wiek_ms']} ms")
    print(f"Początek {t0/MS:g} ms, druga decyzja {td/MS:g} ms, zdjęcie {ti/MS:g} ms")
    print(f"Wiek zdjęcia {(td-ti)/MS:g} ms, wynik: {d['wynik']}")
    for label, row in [('wybrana', d), ('przed decyzją', frames[before]),
                       ('po decyzji', frames[before+1])]:
        time = int(row['obraz_ns'] if row is d else row['ns']) - t0
        print(f"{label:15} {time/MS:4.0f} ms   du = {float(row['du']):8.5f} px   "
              f"dv = {float(row['dv']):8.5f} px   odległość = {distance(row):.5f} px")
    commands = [(int(r['ns'])-t0)//MS for r in decisions if r['wynik'] == 'korekta']
    print('Początki decyzji z poleceniem [ms]', commands)
    start, end, count = episode(frames, t0)
    print(f'Wejście {start/MS:g} ms, potwierdzenie {end/MS:g} ms, liczba klatek {count}')
    return start


if __name__ == '__main__':
    latest = example(4)
    older = example(1)
    print(f'\nRóżnica czasu z obrazów: {(older-latest)/MS:g} ms')
