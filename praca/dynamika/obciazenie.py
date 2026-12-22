"""Porównanie serii A–B–A w jednostkach odczytanych z kontrolera."""
import csv
from pathlib import Path
import re

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from analiza import analyze

ROOT = Path(__file__).resolve().parent
SERIES = ('pomiar_04', 'pomiar_05', 'pomiar_06')
CONDITIONS = [('yaw', .1), ('yaw', .2), ('pitch', .1), ('pitch', .2)]


def verify_model(path, mass):
    text = (path / 'modul.txt').read_text()
    if 'Name: sensor_pod_link' not in text or f'Mass (kg): {mass:.6f}' not in text:
        raise ValueError(f'Nieoczekiwany model w {path}')
    matrix = text.split('Inertial Matrix (kg.m^2):')[1].splitlines()[1:4]
    iyy = float(matrix[1].strip(' []').split()[1])
    offset = float(re.search(r'Inertial Pose .*?\n\s*\[([^ ]+)', text)[1])
    # Środek masy leży na osi X układu korpusu. Przegub obraca się wokół -Y.
    print(path.name, mass, 'kg, Iyy względem środka masy', iyy,
          'względem przegubu', round(iyy + mass*offset**2, 6))
    return iyy


def edge_errors(path):
    """Średnia czasowa błędu bezwzględnego w pierwszych 100 ms rampy i po niej."""
    d = np.genfromtxt(path / 'stany.csv', delimiter=',', names=True)
    with (path / 'polecenia.csv').open() as stream:
        commands = list(csv.DictReader(stream))
    result = {}
    for c in commands:
        axis, angle = c['axis'], float(c['angle_rad'])
        if angle == 0:
            continue
        stamp = int(c['last_state_ns'])
        sel = (d['sim_ns'] >= stamp) & (d['sim_ns'] < stamp + 2500000000)
        t, idx = np.unique(d['sim_ns'][sel], return_index=True)
        ref = d[axis + '_ref_rad'][sel][idx]
        pos = d[axis + '_pos_rad'][sel][idx]
        t = (t - t[np.flatnonzero(abs(ref-ref[0]) > 1e-6)[0]]) / 1e9
        stop = t[np.flatnonzero(abs(ref-angle) < 1e-6)[0]]
        # Alternatywna synchronizacja na podstawie środkowego odcinka rampy.
        core = (ref > .2*angle) & (ref < .8*angle)
        slope, intercept = np.polyfit(t[core], ref[core], 1)
        ramp_start = -intercept / slope
        ramp_end = (angle-intercept) / slope
        values = []
        for start in (0., stop, ramp_start, ramp_end):
            grid = np.r_[start, t[(t > start) & (t < start+.1)], start+.1]
            values.append(np.trapz(np.interp(grid, t, abs(ref-pos)*1000), grid)/.1)
        result[axis, angle, c['repeat']] = values
    return np.array([[result[axis, angle, i] for i in ('1', '2', '3')]
                     for axis, angle in CONDITIONS])


def read_series(folder):
    path = ROOT / folder
    if float((path / 'czas_s.txt').read_text()) != .75:
        raise ValueError('Niezgodny czas trajektorii')
    analyze(path)
    with (path / 'miary.csv').open() as stream:
        rows = list(csv.DictReader(stream))
    values = []
    for axis, angle in CONDITIONS:
        group = [r for r in rows if r['axis'] == axis and float(r['angle_rad']) == angle]
        if sorted(r['repeat'] for r in group) != ['1', '2', '3']:
            raise ValueError('Niekompletne powtórzenia')
        values.append([[float(r[key])*1000 for key in
                        ('tracking_rms_rad', 'settling_s', 'rise_s')] for r in group])
    return np.concatenate([np.array(values), edge_errors(path)], axis=2)


def compare():
    heavy = verify_model(ROOT / SERIES[1], 20.5)
    normal = verify_model(ROOT / SERIES[2], 10.5)
    if not np.isclose(heavy - normal, .0813, atol=.001):
        raise ValueError('Sprawdź momenty bezwładności')
    samples = np.stack([read_series(folder) for folder in SERIES])
    mean = samples.mean(axis=2)
    if not np.isfinite(mean).all():
        raise ValueError('Brak pełnych wyników')
    delta = mean[1] - (mean[0] + mean[2])/2
    restart = mean[2] - mean[0]
    with (ROOT / 'obciazenie.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['axis', 'angle_rad', 'metric', *SERIES, 'B_minus_mean_A', 'A2_minus_A1'])
        for i, (axis, angle) in enumerate(CONDITIONS):
            for j, metric in enumerate(('rms_mrad', 'settling_ms', 'rise_ms',
                                        'start_mae_mrad', 'stop_mae_mrad',
                                        'fit_start_mae_mrad', 'fit_stop_mae_mrad')):
                row = [*mean[:, i, j], delta[i, j], restart[i, j]]
                writer.writerow([axis, angle, metric, *[round(v, 6) for v in row]])
    fig, panels = plt.subplots(2, 2, figsize=(10, 5.8), sharex=True, sharey='col')
    for i, (axis, angle) in enumerate(CONDITIONS):
        panel = panels.flat[i]
        title = 'Azymut' if axis == 'yaw' else 'Elewacja kamery'
        panel.set_title(f'{title}, {angle} rad'.replace('.', ','))
        for x, color in enumerate(('#176484', '#b74916', '#176484')):
            y = samples[x, i, :, 0]
            panel.scatter(x + np.array([-.10, 0, .10]), y, color=color, s=22)
            panel.hlines(y.mean(), x-.22, x+.22, color=color, lw=2)
        panel.set_xticks(range(3), ['A1 · 10 kg', 'B · 20 kg', 'A2 · 10 kg'])
        panel.ticklabel_format(axis='y', useOffset=False, style='plain')
        panel.grid(axis='y', alpha=.25)
    fig.supylabel('RMS błędu nadążania [mrad]')
    fig.supxlabel('Masa korpusu modułu optycznego', fontsize=11)
    fig.tight_layout()
    fig.savefig(ROOT / 'obciazenie.png', dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    compare()
