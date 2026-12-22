"""Porównanie ruchów o jednakowej prędkości i kontrola znaczników czasu."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent


def compare():
    fig, panels = plt.subplots(2, 1, figsize=(9, 6), sharex=True, sharey=True)
    for folder, amplitude, color in [('pomiar_02', .2, '#155d82'), ('pomiar_04', .1, '#bb4c13')]:
        path = root / folder
        duration = float((path / 'czas_s.txt').read_text())
        data = np.genfromtxt(path / 'stany.csv', delimiter=',', names=True)
        cmds = np.genfromtxt(path / 'polecenia.csv', delimiter=',', names=True,
                             dtype=None, encoding='utf8')
        stamps = data['sim_ns']
        diff = np.diff(stamps)
        keep_first = np.r_[True, diff > 0]
        keep_last = np.r_[diff > 0, True]
        print(folder, 'powtórzenia czasu', sum(diff == 0))
        changes = []
        for cmd in cmds:
            axis, target = cmd['axis'], cmd['angle_rad']
            if target == 0:
                continue
            t = (stamps - cmd['last_state_ns']) / 1e9
            ref = data[axis + '_ref_rad']
            error = 1000*(ref - data[axis + '_pos_rad'])
            onset = t[(t >= 0) & (t < 2.5) & (ref > 1e-6)][0]
            t -= onset
            moving = (t >= 0) & (t < duration)
            rms = np.sqrt(np.mean(error[moving]**2))
            for keep in (keep_first, keep_last):
                changes.append(abs(np.sqrt(np.mean(error[moving & keep]**2)) - rms))
            if target == amplitude:
                selected = (t >= -.04) & (t <= 1.8)
                panel = panels[int(axis == 'pitch')]
                label = f'{target} rad w {duration} s'.replace('.', ',') if cmd['repeat'] == 1 else None
                panel.plot(t[selected], error[selected], color=color, alpha=.72,
                           lw=1.1, label=label)
        print('Maksymalna zmiana RMS [mrad]', max(changes))
    for panel, title in zip(panels, ['Azymut', 'Elewacja kamery']):
        panel.set_title(title)
        panel.grid(alpha=.22)
        panel.set_ylabel('Błąd nadążania [mrad]')
        panel.set_xlim(-.04, 1.8)
    panels[0].legend(loc='lower left')
    panels[1].set_xlabel('Czas od początku zmiany referencji [s]')
    fig.tight_layout()
    fig.savefig(root / 'porownanie.png', dpi=160)


if __name__ == '__main__':
    compare()
