"""Miary dynamiki w czasie symulacji, dla ruchów z pozycji zerowej."""
import csv
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def first_time(t, mask):
    indices = np.flatnonzero(mask)
    return t[indices[0]] if indices.size else np.nan


def analyze(directory):
    data = np.genfromtxt(directory / 'stany.csv', delimiter=',', names=True)
    with (directory / 'polecenia.csv').open() as stream:
        commands = list(csv.DictReader(stream))
    stamps = data['sim_ns']
    if len(commands) != 24 or np.any(np.diff(stamps) < 0):
        raise ValueError('Niepełna seria lub nieciągły czas')
    print("Powtórzone znaczniki czasu:", np.sum(np.diff(stamps) == 0))
    print('Liczba próbek, mediana i maksimum odstępu [ms]:',
          len(stamps), np.median(np.diff(stamps))/1e6, np.max(np.diff(stamps))/1e6)
    fig, panels = plt.subplots(2, 2, figsize=(10, 6), sharex=True)
    axes = {'yaw': 'Azymut', 'pitch': 'Elewacja kamery'}
    results = []
    for command in commands:
        target = float(command['angle_rad'])
        if target == 0:
            continue
        axis = command['axis']
        start = int(command['last_state_ns'])
        times = (stamps - start) / 1e9
        window = (times >= 0) & (times < 2.5)
        reference = data[axis + '_ref_rad'][window]
        position = data[axis + '_pos_rad'][window]
        elapsed = times[window]
        if elapsed[-1] < 2.45 or abs(position[0]) > 0.001 or abs(reference[-1]-target) > 1e-5:
            raise ValueError(f'Niepoprawny stan początkowy lub końcowy: {command}')
        onset = first_time(elapsed, abs(reference - reference[0]) > 1e-6)
        if not np.isfinite(onset):
            raise ValueError('Brak ruchu referencji')
        t = elapsed - onset
        if t[-1] < 2.0:
            raise ValueError('Za krótka obserwacja po rozpoczęciu ruchu')
        band = abs(position-target) <= 0.02 * target
        settled = first_time(t, np.logical_and.accumulate(band[::-1])[::-1])
        if t[-1] - settled < 0.25:
            settled = np.nan
        rise = first_time(t, position >= 0.9*target) - first_time(t, position >= 0.1*target)
        overshoot = max(0, 100*(position.max()-target)/target)
        motion = (t >= 0) & (t < 1.5)
        rms = np.sqrt(np.mean((reference[motion]-position[motion])**2))
        tail = (t >= 1.8) & (t < 2.0)
        final = np.mean(abs(position[tail]-target))
        results.append([axis, target, command['repeat'], onset, rise, settled, overshoot,
                        rms, final, np.max(np.diff(t))])
        if command['repeat'] == '1':
            col = int(target > 0.15)
            row = int(axis == 'pitch')
            panel = panels[row, col]
            panel.axhspan(0.98*target, 1.02*target, color='#c0ded2', alpha=0.7)
            panel.plot(t, reference, '--', color='#ae481d', label='Trajektoria zadana')
            panel.plot(t, position, color='#135881', label='Położenie zmierzone')
            panel.set_title(f'{axes[axis]}, {target:.1f} rad'.replace('.', ','))
            panel.grid(alpha=0.2)
            panel.set_xlim(-0.1, 2.1)
    panels[0, 0].legend(fontsize=8)
    fig.supxlabel('Czas od pierwszej zmiany referencji [s]')
    fig.supylabel('Położenie [rad]')
    fig.tight_layout()
    fig.savefig(directory / 'odpowiedz.png', dpi=180)
    with (directory / 'miary.csv').open('w', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(['axis', 'angle_rad', 'repeat', 'ref_start_from_last_state_s',
                         'rise_s', 'settling_s', 'overshoot_pct', 'tracking_rms_rad',
                         'final_mae_rad', 'max_gap_s'])
        writer.writerows(results)
    for axis in axes:
        for target in (0.1, 0.2):
            values = np.array([r[3:] for r in results if r[:2] == [axis, target]])
            if len(values) != 3:
                raise ValueError('Brak trzech powtórzeń')
            print(axis, target, 'średnie', values.mean(axis=0), 'zakres czasu regulacji',
                  values[:, 2].min(), values[:, 2].max())


if __name__ == '__main__':
    analyze(Path(sys.argv[1]))
