"""Kontrola modelu pozycyjnego i próbkowania. Tylko archiwalne kąty Gazebo."""
import csv

import numpy as np

from porownanie import HERE, PROFILES, measure


def model(ref, initial):
    # Hipoteza dla zapisu controller_state. Jeden krok na wiersz, nie na unikalny czas.
    out = np.empty(len(ref))
    out[0] = initial
    for i in range(1, len(ref)):
        out[i] = out[i-1] + .1 * (ref[i] - out[i-1])
    return out


def check(t, ref, q, duration):
    window = (t >= -.5) & (t < 2.4)
    t, ref, q = t[window], ref[window], q[window]
    if np.any(np.diff(t) < 0) or not np.isfinite([t, ref, q]).all():
        raise ValueError('Nieprawidłowy zapis')
    estimate = model(ref, q[0])
    residual = estimate - q
    stop = np.flatnonzero(ref >= .1 - 1e-8)[0]
    active = (ref > 1e-6) & (t <= t[stop] + .2)
    result = dict(rms_urad=1e6*np.mean(residual[active]**2)**.5,
                  maks_abs_urad=1e6*np.max(abs(residual[active])))
    for n in (0, 10, 20):
        result[f'dt_{n}_ms'] = 1e3*(t[stop+n]-t[stop])
        result[f'uchyb_{n}_mrad'] = 1e3*(.1-q[stop+n])

    # Zachowujemy tę samą konwencję interpolacji co w porownanie.py.
    t, first = np.unique(t, return_index=True)
    q = q[first]
    result['D200_proc'] = measure(t, q, duration)['D200_proc']
    result['model_D200_proc'] = measure(t, estimate[first], duration)['D200_proc']
    for hz in (30, 60):
        excess = []
        for phase in np.arange(100)/100:
            grid = (np.arange(-hz, 3*hz)+phase)/hz
            grid = grid[(grid >= t[0]) & (grid <= t[-1])]
            m = measure(grid, np.interp(grid, t, q), duration)
            excess.append(m['nadwyzka200_pp'])
        result[f'min_{hz}Hz_pp'] = min(excess)
        result[f'maks_{hz}Hz_pp'] = max(excess)
    return {name: round(float(value), 7) for name, value in result.items()}


def rows():
    for series, duration in PROFILES.items():
        folder = HERE.parent/'dynamika'/f'pomiar_{series}'
        states = np.genfromtxt(folder/'stany.csv', delimiter=',', names=True,
                               usecols=('sim_ns', 'yaw_ref_rad', 'yaw_pos_rad'))
        with (folder/'polecenia.csv').open() as f:
            moves = [r for r in csv.DictReader(f)
                     if r['axis'] == 'yaw' and float(r['angle_rad']) == .1]
        if sorted(m['repeat'] for m in moves) != ['1', '2', '3']:
            raise ValueError('Niekompletna seria')
        for move in moves:
            t = (states['sim_ns']-int(move['last_state_ns']))/1e9
            yield dict(seria=series, proba=move['repeat'], T_s=duration,
                       **check(t, states['yaw_ref_rad'], states['yaw_pos_rad'], duration))


if __name__ == '__main__':
    data = list(rows())
    with (HERE/'kontrola.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
    for duration in PROFILES.values():
        sub = [r for r in data if r['T_s'] == duration]
        print('T [s]', duration)
        for key in ('D200_proc', 'model_D200_proc', 'rms_urad'):
            print(key, np.median([r[key] for r in sub]))
