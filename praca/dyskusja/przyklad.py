"""Jedna para serii głównej. Python 3, bez ROS i bibliotek dodatkowych."""
import csv
import gzip
from math import atan, hypot, acos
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


def axis(t0):
    """Próbki osi z symulatora. Kąt między osią i kierunkiem do środka kuli."""
    values = []
    with gzip.open(DATA / 'poza_1.csv.gz', 'rt') as stream:
        for r in csv.DictReader(stream):
            t = int(r['ns']) - t0
            if not 0 <= t <= 12000 * MS:
                continue
            optical = tuple(float(r[k]) for k in ('fx', 'fy', 'fz'))
            direction = tuple(v - float(r[k]) for v, k in zip((5, -0.35, 1.25), 'xyz'))
            dot = sum(a*b for a, b in zip(optical, direction))
            cosine = dot / (hypot(*optical) * hypot(*direction))
            values.append((t, acos(min(1., max(-1., cosine)))))
    if (not values or values[0][0] >= 5*MS or values[-1][0] <= 11995*MS
            or any(b[0]-a[0] != 5*MS for a, b in zip(values, values[1:]))):
        raise ValueError('Nieciągły zapis osi')
    return values


def crossings(values, radius):
    limit = atan(radius / 1108.7654)
    arrivals, departures = [], []
    inside = False
    for t, angle in values:
        if angle <= limit and not inside:
            arrivals.append(t)
        if angle > limit and inside:
            departures.append(t - 5*MS)
        inside = angle <= limit
    if not inside:
        raise ValueError('Oś poza pasmem na końcu próby')
    departures.append(values[-1][0])
    confirmed = next(t for t, end in zip(arrivals, departures) if end-t >= 1800*MS)
    print(f'Oś, {radius} px. Pierwsze wejście {arrivals[0]/MS:g} ms, '
          f'pierwszy pobyt {(departures[0]-arrivals[0])/MS:g} ms, '
          f'ostatnie wejście {arrivals[-1]/MS:g} ms, '
          f'początek potwierdzonego pobytu {confirmed/MS:g} ms')
    return confirmed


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
    values = axis(t0)
    return start, crossings(values, 4), crossings(values, 7)


if __name__ == '__main__':
    latest = example(4)
    older = example(1)
    print('\nPróba 1 minus próba 4. Te same ruchy, trzy sposoby oceny.')
    for label, a, b in zip(('Z obrazów przy 4 px', 'Z osi przy 4 px', 'Z osi przy 7 px'), older, latest):
        print(f'{label}   {a/MS:g} − {b/MS:g} = {(a-b)/MS:g} ms')
