"""Analiza zarejestrowanych klatek niezależnie od wyboru klatki przez sterownik."""
import csv
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def read(path):
    return np.genfromtxt(path, delimiter=',', names=True, dtype=None, encoding='utf8')


def confirm(t, error, max_gap=2/30):
    """Czas wejścia do pasma potwierdzonego przez 1,8 s, z kontrolą luk."""
    start = None
    for i, (ts, e) in enumerate(zip(t, error)):
        if i and ts-t[i-1] > max_gap+1e-9:
            start = None
        if not np.isfinite(e) or e > 4:
            start = None
        elif start is None:
            start = ts
        elif ts-start >= 1.8-1e-9:
            return start
    return np.nan


def optical_coordinates(yaw, pitch):
    """Współrzędne środka znacznika w układzie optycznym kamery."""
    sy, cy = np.sin(yaw), np.cos(yaw)
    sp, cp = np.sin(pitch), np.cos(pitch)
    # Obliczenie w układzie platformy po obrocie yaw. Kamera w (0.14, 0, -0.04).
    x = 5*cy-.35*sy - (.14*cp+.04*sp)
    y = -5*sy-.35*cy+.4
    z = 1.25-.59 - (.14*sp-.04*cp)
    return -y, x*sp-z*cp, x*cp+z*sp


def optical_error(yaw, pitch):
    u, v, depth = optical_coordinates(yaw, pitch)
    return 1000*np.arctan2(np.hypot(u, v), depth)


def trial(block, frames, states, decisions):
    d = decisions
    t0 = d['ns'][0]
    age = (d['ns']-d['obraz_ns'])/1e6
    if len(d) != 7 or np.max(abs(np.diff(d['ns'])/1e9-1.8)) > .05:
        raise ValueError('Niezgodny rytm decyzji')
    if np.any(age < d['wiek_ms']) or not np.isin(d['obraz_ns'], frames['ns']).all():
        raise ValueError('Niezgodny czas obrazu')
    if not np.isin(d['stan_ns'], states['ns']).all():
        raise ValueError('Brak stanu użytego w decyzji')
    t = (frames['ns']-t0)/1e9
    err = np.hypot(frames['du'], frames['dv'])
    if np.any(np.diff(t) <= 0) or t[0] > 0 or t[-1] < 12:
        raise ValueError('Nieciągły zapis klatek')
    window = (t >= 0) & (t <= 12)
    t, err = t[window], err[window]
    entry = confirm(t, err)
    later_exit = np.any((t >= entry+1.8) & (err > 4))
    ts, idx = np.unique(states['ns'], return_index=True)
    q = states[idx]
    end = (ts >= t0+11e9) & (ts < t0+12e9)
    angle = optical_error(q['yaw'][end], q['pitch'][end])
    if len(angle) < 100:
        raise ValueError('Niepełny zapis końcowy')
    # Niezależna kontrola projekcji w spoczynku, z kalibracji CameraInfo.
    u, v, z = optical_coordinates(q['yaw'][end], q['pitch'][end])
    reprojection = np.hypot(np.median(1108.7654*u/z)-np.nanmedian(frames['du'][window][t>=11]),
                            np.median(1108.7654*v/z)-np.nanmedian(frames['dv'][window][t>=11]))
    # Pierwsza decyzja po rozpoczęciu ruchu.
    k = 1
    delta = [np.diff(np.interp([d['obraz_ns'][k], d['stan_ns'][k]], ts, q[field]))[0]
             for field in ('yaw', 'pitch')]
    errors = np.hypot(d['du'], d['dv'])
    ref = np.searchsorted(t, (d['ns'][k]-t0)/1e9, side='right')-1
    if ref < 0:
        raise ValueError('Brak klatki kontrolnej')
    # Kontrola wrażliwości na brak pojedynczych klatek i na fazę próbkowania.
    after = ref+1
    stable_side = ((err[ref] <= 4) == (err[after] <= 4)
                   and np.isfinite(err[ref:after+1]).all()
                   and t[after]-t[ref] <= 2/30)
    disagreement = int((errors[k] <= 4) != (err[ref] <= 4)) if stable_side else -1
    return dict(blok=block, proba=d['proba'][0], rad=d['odchylenie_rad'][0],
                wariant_ms=d['wiek_ms'][0], min_ms=age.min(), max_ms=age.max(),
                wiek2_ms=age[k], stan2_ms=(d['ns'][k]-d['stan_ns'][k])/1e6,
                ruch2_mrad=1000*np.hypot(*delta), start_px=errors[0], decyzja2_px=errors[k],
                kontrola2_px=err[ref], po2_px=err[after],
                rozbieznosc2=disagreement, wynik2=d['wynik'][k], publikacje=sum(d['wynik']=='korekta'),
                wejscie_s=entry, wejscie_100ms_s=confirm(t,err,.1),
                wyjscie=int(later_exit), koniec_px=np.nanmedian(err[t >= 11]),
                koniec_mrad=np.median(angle), klatki=len(t), brak=sum(~np.isfinite(err)),
                luka_ms=1000*max(np.diff(np.r_[0, t, 12])), projekcja_px=reprojection), t, err


def analyze(path, blocks=3):
    results = []
    fig, panels = plt.subplots(2, 3, figsize=(11, 6), sharex=True, sharey=True)
    for block in range(1, blocks+1):
        files = [read(path / f'{name}_{block}.csv') for name in ('obrazy','stany','decyzje')]
        conditions = set()
        for i in range(1, 7):
            f, s, d = [x[x['proba']==i] for x in files]
            result, t, err = trial(block, f, s, d)
            results.append(result)
            a, w = result['rad'], result['wariant_ms']
            conditions.add((a,w))
            panel = panels[[.1,.2].index(a), [0,200,300].index(w)]
            panel.plot(t, err, label=f'Blok {block}', lw=1.35,
                       color=['#006687','#d36524','#663c96'][block-1], alpha=.82)
            panel.set_title(f'{a:.1f} rad · '.replace('.', ',') + (f'≥ {w} ms' if w else 'najnowsza'))
        if len(conditions) != 6:
            raise ValueError('Powtórzony warunek w bloku')
    for ax in panels.flat:
        ax.axhspan(0, 4, color='#d7eee3', zorder=-1)
        ax.axhline(4, color='#307e58', lw=.9, ls='--')
        ax.set_yscale('symlog', linthresh=4)
        ax.set_yticks([0,2,4,10,30,100,250], labels=['0','2','4','10','30','100','250'])
        ax.set_xlim(0,12)
        ax.grid(alpha=.18)
    panels[0,0].legend(fontsize=8, loc='upper right')
    fig.supxlabel('Czas od pierwszej decyzji [s]')
    fig.supylabel('Błąd na bieżącym obrazie [px]')
    fig.tight_layout()
    fig.savefig(path / 'przebiegi.png', dpi=160)
    plt.close(fig)
    with (path / 'wyniki.csv').open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=results[0].keys(), lineterminator='\n')
        writer.writeheader()
        for row in results:
            writer.writerow({k:round(v,5) if isinstance(v,float) else v for k,v in row.items()})


if __name__ == '__main__':
    analyze(Path(sys.argv[1]))
