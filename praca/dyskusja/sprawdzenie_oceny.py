"""Kontrola po zamknięciu pomiarów. Czyta archiwum, niczego nie nadpisuje."""
import csv
import gzip
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SERIES = ('opoznienia/seria_01', 'faza/seria_01', 'weryfikacja/seria_02',
          'wspolrzedne/seria_01')
RADII = (3, 4, 5, 6, 7)
MS = 1_000_000


def read(path):
    with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as file:
        return list(csv.DictReader(file))


def entry(t, error, radius):
    """Pierwszy odcinek o długości co najmniej 1800 ms. Czasy wejściowe w ns."""
    valid = np.isfinite(error) & (error <= radius)
    if not valid.any():
        return None
    gap = np.diff(t) * 30 > 2_000 * MS
    starts = np.flatnonzero(valid & np.r_[True, gap | ~valid[:-1]])
    ends = np.flatnonzero(valid & np.r_[gap | ~valid[1:], True])
    confirmed = starts[t[ends] - t[starts] >= 1800 * MS]
    return int(t[confirmed[0]]) / MS if len(confirmed) else None


def check(condition, message):
    if not condition:
        raise ValueError(message)


def review(folder):
    pilot = folder.parent.name == 'opoznienia'
    ab = folder.parent.name == 'wspolrzedne'
    summary = read(folder / ('wyniki.csv' if pilot else 'proby.csv'))
    groups = {}
    initial = []
    frame_count = decision_count = 0
    for block in ('1', '2', '3'):
        decisions = read(folder / f'decyzje_{block}.csv')
        images = read(folder / (f'obrazy_{block}.csv' + ('' if pilot else '.gz')))
        if not pilot:
            p = np.loadtxt(folder / f'poza_{block}.csv.gz', delimiter=',', skiprows=1)
            stamp = p[:, 0].astype(np.int64)
            axis = p[:, 4:7]
            direction = [5., -.35, 1.25] - p[:, 1:4]
            dot = np.sum(axis * direction, axis=1)
            angle = np.arctan2(np.linalg.norm(np.cross(axis, direction), axis=1), dot)
        rows = [r for r in summary if r['blok'] == block]
        count = 6 if pilot else (12 if folder.parent.name == 'faza' else 4)
        expected = {str(n) for n in range(1, count + 1)}
        check(len(rows) == count and len(decisions) == count * 7 and
              all({v['proba'] for v in group} == expected for group in (rows, decisions, images)),
              f'Niekompletny blok {block} w {folder}')
        for row in rows:
            trial = row['proba']
            label = f'{folder.parent.name}, blok {block}, próba {trial}'
            d = [v for v in decisions if v['proba'] == trial]
            check(len(d) == 7, label)
            decision_count += len(d)
            zero = int(d[0]['ns'])
            version = row.get('wersja', 'A')
            frames = [v for v in images if v['proba'] == trial]
            stamps = np.array([int(v['ns']) for v in frames])
            xy = np.array([(float(v['du']), float(v['dv'])) for v in frames])
            check(stamps[0] <= zero and stamps[-1] >= zero + 12000 * MS and
                  np.all(np.diff(stamps) > 0) and np.isfinite(xy).all(), label)
            if int(d[0]['wiek_ms']) == 300:
                used = int(d[0]['obraz_ns'])
                stationary = xy[(stamps >= zero - 300*MS) & (stamps < zero)]
                check(len(stationary) and np.count_nonzero(stamps == used) == 1, label)
                initial.append(((zero - used) / MS,
                                np.linalg.norm(stationary - xy[stamps == used], axis=1).max()))
            for v in d:
                shot = int(v['obraz_ns'])
                check(int(v['ns']) - shot >= MS * int(v['wiek_ms']), label)
                found = xy[stamps == shot]
                check(np.array_equal(found, [[float(v['du']), float(v['dv'])]]), label)
                check(v.get('wersja', 'A') == version, label)
                point = found[0] + (0.5 if version == 'B' else 0)
                check(v['wynik'] == ('korekta' if np.linalg.norm(point) > 4 else 'pasmo'), label)
            window = (stamps >= zero) & (stamps <= zero + 12000 * MS)
            check(window.sum() == int(row['klatki']), label)
            frame_count += int(window.sum())
            # W porównaniu A/B obie wersje oceniono z obrazów w konwencji B.
            error = np.linalg.norm(xy[window] + (0.5 if ab else 0), axis=1)
            check(entry(stamps[window] - zero, error, 4) ==
                  round(1000 * float(row['obraz_s' if ab else 'wejscie_s'])), label)
            if pilot:
                continue
            mask = (stamp >= zero) & (stamp <= zero + 12000 * MS)
            t = stamp[mask] - zero
            check(0 <= t[0] < 5*MS and 0 <= 12000*MS - t[-1] < 5*MS
                  and np.all(np.diff(t) == 5*MS), label)
            alpha = angle[mask]
            check(np.all(np.isfinite(alpha)) and np.all(alpha < np.pi/2), label)
            px = 1108.7654 * np.tan(alpha)
            times = {r: entry(t, px, r) for r in RADII}
            check(times[4] == round(float(row['gz_wejscie_s']) * 1000), label)
            outside = np.flatnonzero(px > 4)
            check(len(outside) and outside[-1] + 1 < len(t) and
                  t[outside[-1]+1] / MS == times[4], label)
            check(abs(1000 * np.median(alpha[t >= 11000*MS]) -
                      float(row['gz_koniec_mrad'])) < 1e-5, label)
            key = (block, float(d[0]['odchylenie_rad']), row['faza_ms'], version)
            age = int(d[0]['wiek_ms'])
            pair = groups.setdefault(key, {})
            check(age not in pair and age == int(row['min_ms' if ab else 'wariant_ms']), label)
            before = px[t <= int(d[1]['ns']) - zero][-1]
            pair[age] = (times, before, (int(d[1]['ns']) - int(d[1]['obraz_ns'])) / MS,
                         sum(v['wynik'] == 'korekta' for v in d), d[1]['wynik'])
    print(folder.parent.name, 'próby, decyzje, klatki w oknach 12 s:',
          len(summary), decision_count, frame_count)
    if initial:
        ages, distances = zip(*initial)
        print(f'  Pierwsze klatki dla minimum 300 ms, n = {len(initial)}. '
              f'Wiek {min(ages)} do {max(ages)} ms. '
              f'Największa różnica względem okna 300 ms: {max(distances)} px.')
    return groups


def report(groups):
    """Porównanie minimum 200 ms z najnowszym obrazem. Bez łączenia serii."""
    for amplitude in sorted({abs(k[1]) for k in groups}):
        pairs = [(g[200], g[0]) for k, g in groups.items() if abs(k[1]) == amplitude]
        before = [v[1] for k, g in groups.items() if abs(k[1]) == amplitude for v in g.values()]
        print(f'  |a| = {amplitude} rad. Przed drugą decyzją, wszystkie warianty wieku: '
              f'{min(before):.4f} do {max(before):.4f} px z osi')
        print('  Różnice wieku przy drugiej decyzji [ms]:', [a[2]-b[2] for a, b in pairs])
        for r in RADII:
            values = [(a[0][r]-b[0][r], a[3], a[4]) for a, b in pairs
                      if a[0][r] is not None and b[0][r] is not None]
            print(f'  {r} px, {len(values)}/{len(pairs)} par. '
                  'Różnica czasu [ms], liczba poleceń i druga decyzja przy starszej klatce:', values)


if __name__ == '__main__':
    for name in SERIES:
        report(review(ROOT / name))
