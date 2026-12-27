"""Porównanie przebiegów jednej osi po pomiarze. Nie steruje kamerą."""
import argparse
import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PROFILES = {'02': 1.5, '04': .75}


def measure(t, x, duration):
    """Czas w sekundach od polecenia. Położenie w radianach albo pikselach."""
    t, x = np.asarray(t, float), np.asarray(x, float)
    if duration not in PROFILES.values():
        raise ValueError('Nieznany czas ruchu')
    if t.ndim != 1 or t.shape != x.shape or not len(t) or not np.isfinite(t).all():
        raise ValueError('Niezgodne dane')
    if np.any(np.diff(t) <= 0):
        raise ValueError('Nieuporządkowany czas')
    window = (t >= -.5) & (t < 2.4)
    t, x = t[window], x[window]
    if len(t) < 2 or t[0] > -.5+2/30 or t[-1] < 2.4-2/30:
        raise ValueError('Niepełne okno ruchu')
    if np.max(np.diff(t)) > 2/30+1e-9 or not np.isfinite(x).all():
        raise ValueError('Luka w zapisie czasu lub położenia')
    begin = x[t < -.1]
    end = x[t >= 2]
    x0, x1 = np.median(begin), np.median(end)
    if abs(x1-x0) < 1e-9:
        raise ValueError('Brak mierzalnej zmiany położenia')
    u = (x-x0)/(x1-x0)

    def crossing(p):
        idx = np.flatnonzero((u[:-1] < p) & (u[1:] >= p) & (t[1:] >= 0))
        if not len(idx):
            raise ValueError('Nie znaleziono przejścia przez próg')
        j = idx[0]
        return t[j] + (p-u[j])*(t[j+1]-t[j])/(u[j+1]-u[j])

    a, b, c = [crossing(level) for level in (.1, .5, .9)]
    if not 0 <= a < b < c < 2:
        raise ValueError('Nieprawidłowa kolejność lub czas przejść')
    probe = b + duration/2 + .2
    if probe + 1/30 > t[-1]:
        raise ValueError('Brak końca przebiegu')
    result = dict(start=x0, koniec=x1, zakres=x1-x0, krok_ms=np.median(np.diff(t))*1000,
                  luka_ms=np.max(np.diff(t))*1000, t50_s=b, t10_90_s=c-a, ocena_s=probe)
    # Ta sama siatka próbek i ta sama chwila połowy ruchu co w pomiarze.
    ideal = np.clip(.5+(t-b)/duration, 0, 1)
    for lag in (200, 300):
        # To interpolacja po doświadczeniu. Nie symuluje bufora sterownika.
        def difference(at, values=u):
            old, now = np.interp([at-lag/1000, at], t, values)
            return 100*abs(now-old)
        result[f'D{lag}_proc'] = difference(probe)
        result[f'ideal{lag}_proc'] = difference(probe, ideal)
        result[f'nadwyzka{lag}_pp'] = difference(probe)-difference(probe, ideal)
        offsets = (-1/30, 0, 1/30)
        vals = [difference(probe+d) for d in offsets]
        result[f'D{lag}_min_proc'] = min(vals)
        result[f'D{lag}_max_proc'] = max(vals)
        for label, delta in [('wczesniej', -1/30), ('pozniej', 1/30)]:
            result[f'nadwyzka{lag}_{label}_pp'] = (
                difference(probe+delta)-difference(probe+delta, ideal))
        result[f'D{lag}_jedn'] = result[f'D{lag}_proc'] * abs(x1-x0)/100
    return {k: round(float(v), 9) for k, v in result.items()}


def gazebo():
    for series, duration in PROFILES.items():
        folder = HERE.parent/'dynamika'/f'pomiar_{series}'
        if float((folder/'czas_s.txt').read_text()) != duration:
            raise ValueError('Zmienione parametry serii')
        data = np.genfromtxt(folder/'stany.csv', delimiter=',', names=True,
                             dtype=None, encoding='utf8')
        if np.any(np.diff(data['sim_ns']) < 0):
            raise ValueError('Cofnięcie czasu Gazebo')
        stamps, first = np.unique(data['sim_ns'], return_index=True)
        with (folder/'polecenia.csv').open() as f:
            moves = [r for r in csv.DictReader(f)
                     if r['axis']=='yaw' and float(r['angle_rad'])==.1]
        if sorted(r['repeat'] for r in moves) != ['1','2','3']:
            raise ValueError('Brak trzech prób dla azymutu')
        for move in moves:
            t = (stamps-int(move['last_state_ns']))/1e9
            yield dict(seria=series, proba=move['repeat'], T_s=duration, jednostka='rad',
                       **measure(t, data['yaw_pos_rad'][first], duration))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--usb', type=Path, help='CSV jednej próby z kolumnami t_s,x_px')
    parser.add_argument('--czas', type=float, choices=list(PROFILES.values()))
    args = parser.parse_args()
    if args.usb:
        if args.czas is None:
            parser.error('Podaj --czas 1.5 lub --czas 0.75')
        data = np.genfromtxt(args.usb, delimiter=',', names=True, ndmin=1)
        print(measure(data['t_s'], data['x_px'], args.czas))
        return
    if args.czas is not None:
        parser.error('Opcja --czas wymaga --usb')
    rows = list(gazebo())
    with (HERE/'odniesienie.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    for series, duration in PROFILES.items():
        group = [r for r in rows if r['seria']==series]
        print('Gazebo, czas zadany', duration, 's')
        for k in ('t10_90_s','D200_proc','D300_proc'):
            v = [r[k] for r in group]
            print(k, 'mediana, min, maks.', np.round([np.median(v), min(v), max(v)], 4))


if __name__ == '__main__':
    main()
