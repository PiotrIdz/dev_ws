"""Kontrola kryterium czasowego z kierunku kamery. Bez uruchamiania symulacji."""
import csv
import gzip
from collections import defaultdict
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
SERIES = {'glowna': 'faza/seria_01', 'weryfikacja': 'weryfikacja/seria_02',
          'porownanie': 'wspolrzedne/seria_01'}
STEP = 5_000_000  # ns
LIMIT = np.arctan(4 / 1108.7654)


def entries(t, inside):
    """Czasy od pierwszej decyzji. Obserwacja kończy się po 12 s."""
    if (len(t) != len(inside) or not len(t) or np.any(np.diff(t) != STEP)
            or not 0 <= t[0] < STEP or not 0 <= 12_000_000_000-t[-1] < STEP):
        raise ValueError('Nieciągły zapis osi lub niepełne okno')
    start = np.flatnonzero(inside & ~np.r_[False, inside[:-1]])
    stop = np.flatnonzero(inside & ~np.r_[inside[1:], False])
    if not len(start):
        return None, None, None, None
    duration = t[stop] - t[start]
    good = start[duration >= 1_800_000_000]
    return (t[start[0]], t[good[0]] if len(good) else None,
            t[start[-1]] if inside[-1] else None, duration[0])


def read_rows(path):
    with path.open(newline='', encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def evaluate(series, folder):
    path = HERE.parent / folder
    summary = read_rows(path / 'proby.csv')
    for block in ('1', '2', '3'):
        decisions = defaultdict(list)
        for row in read_rows(path / f'decyzje_{block}.csv'):
            decisions[row['proba']].append(row)
        with gzip.open(path / f'poza_{block}.csv.gz', 'rt') as f:
            pose = np.loadtxt(f, delimiter=',', skiprows=1)
        stamp = pose[:, 0].astype(np.int64)
        if np.any(np.diff(stamp) <= 0):
            raise ValueError('Nieuporządkowany czas symulacji')
        axis = pose[:, 4:7]
        direction = np.array([5., -.35, 1.25]) - pose[:, 1:4]
        # Kąt wyznaczony z długości różnicy unormowanych wektorów.
        direction /= np.linalg.norm(direction, axis=1)[:, None]
        axis /= np.linalg.norm(axis, axis=1)[:, None]
        angle = 2*np.arcsin(np.linalg.norm(direction-axis, axis=1)/2)
        if not np.all(np.isfinite(angle)):
            raise ValueError('Brak wartości kąta')
        for r in summary:
            if r['blok'] != block:
                continue
            d = decisions[r['proba']]
            if len(d) != 7:
                raise ValueError('Niepełny zapis decyzji')
            zero = int(d[0]['ns'])
            shot = int(d[1]['obraz_ns'])
            left = np.searchsorted(stamp, shot, side='right') - 1
            right = np.searchsorted(stamp, shot)
            if (left < 0 or right >= len(stamp) or stamp[right]-stamp[left] > STEP
                    or not zero <= shot <= int(d[1]['ns'])):
                raise ValueError('Brak próbek orientacji przy drugiej klatce')
            i = np.searchsorted(stamp, zero)
            j = np.searchsorted(stamp, zero + 12_000_000_000, side='right')
            t = stamp[i:j] - zero
            first, confirmed, last, duration = entries(t, angle[i:j] <= LIMIT)
            if confirmed != round(float(r['gz_wejscie_s'])*1e9):
                raise ValueError(f"Niezgodny czas z tabelą prób {series} {block} {r['proba']}")
            def ms(x):
                if x is not None and x % 1_000_000:
                    raise ValueError('Czas spoza siatki 1 ms')
                return None if x is None else int(x)//1_000_000
            yield dict(seria=series, blok=block, proba=r['proba'], wersja=r.get('wersja','A'),
                       rad=d[0]['odchylenie_rad'], faza_ms=r['faza_ms'], minimum_ms=d[0]['wiek_ms'],
                       decyzja2_ms=ms(int(d[1]['ns'])-zero), zdjecie2_ms=ms(shot-zero),
                       lewa_ms=ms(stamp[left]-zero), prawa_ms=ms(stamp[right]-zero),
                       kat_lewy_mrad=round(1000*angle[left], 8),
                       kat_prawy_mrad=round(1000*angle[right], 8),
                       pierwszy_ms=ms(first), potwierdzony_ms=ms(confirmed), ostatni_ms=ms(last),
                       pierwszy_pobyt_ms=ms(duration))


def figure(rows):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FuncFormatter

    cases = [r for r in rows if r['seria']=='glowna' and r['rad']=='0.2'
             and r['minimum_ms'] in ('0','200')]
    fig, panels = plt.subplots(1, 2, figsize=(9.2, 3.75), sharey=True)
    for panel, phase in zip(panels, ('15','75')):
        panel.set_title(f'Faza {phase} ms', fontsize=12)
        for block in (1, 2, 3):
            for minimum, color, marker, offset in [('0','#202020','o',.15),
                                                   ('200','#575757','s',-.15)]:
                r, = (r for r in cases if r['blok']==str(block) and r['faza_ms']==phase
                      and r['minimum_ms']==minimum)
                lo, hi = r['pierwszy_ms']/1000, r['ostatni_ms']/1000
                y = 4-block+offset
                panel.plot([lo,hi],[y,y], color=color, lw=1.1, ls='-' if minimum=='0' else '--')
                panel.plot(lo,y,marker=marker,ms=6,mfc='white',mec=color,mew=1.4)
                panel.plot(hi,y,marker=marker,ms=6,color=color)
        panel.set(xlim=(1.25,4.65), ylim=(.55,3.55), yticks=[3,2,1],
                  yticklabels=['Blok 1','Blok 2','Blok 3'], xticks=np.arange(1.5,4.6,.5))
        panel.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:.1f}'.replace('.',',')))
        panel.grid(axis='x', color='.87', linewidth=.7)
        panel.tick_params(length=0, pad=6, labelsize=10)
        panel.spines[:].set_visible(False)
    fig.subplots_adjust(left=.085,right=.98,bottom=.29,top=.88,wspace=.08)
    fig.text(.53,.14,'Czas od pierwszej decyzji [s]',ha='center',fontsize=11)
    from matplotlib.lines import Line2D
    handles=[Line2D([],[],color='.12',marker='o',label='Najnowsza klatka'),
             Line2D([],[],color='.34',marker='s',ls='--',label='Minimalny wiek 200 ms')]
    fig.legend(handles=handles,ncol=2,loc='lower center',frameon=False,fontsize=10)
    fig.savefig(HERE/'wejscia.png',dpi=240)
    plt.close(fig)


def main():
    rows = [r for s,p in SERIES.items() for r in evaluate(s,p)]
    if [sum(r['seria'] == k for r in rows) for k in SERIES] != [36,12,12]:
        raise ValueError('Oczekiwano 36, 12 i 12 prób z zapisem osi')
    with (HERE/'wejscia.csv').open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    figure(rows)
    for series in SERIES:
        trials = [r for r in rows if r['seria'] == series]
        print(series, 'prób', len(trials), 'potwierdzone = ostatnie',
              sum(r['potwierdzony_ms']==r['ostatni_ms'] for r in trials))
        pairs = defaultdict(list)
        for r in trials:
            if r['minimum_ms'] == '0':
                continue
            ref, = (b for b in trials if b['minimum_ms']=='0' and
                    all(b[k]==r[k] for k in ('blok','wersja','rad','faza_ms')))
            key = r['rad'], r['minimum_ms'], r['wersja']
            pairs[key].append([r[k]-ref[k] if None not in (r[k],ref[k]) else None
                               for k in ('pierwszy_ms','potwierdzony_ms','ostatni_ms')])
        for key, values in pairs.items():
            print(key, 'różnice w ms (min, mediana, maks.)')
            for col in zip(*values):
                print((min(col),median(col),max(col)) if None not in col else 'brak wyniku')


if __name__ == '__main__':
    main()
