"""Ocena serii kontrolnej, z zachowaniem definicji miar z serii głównej."""
from pathlib import Path
import sys

import numpy as np
from plan import plan

PRACA = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PRACA / d) for d in ('faza', 'teoria', 'opoznienia')]
from ocena import measures, save, source
from analiza import read, trial, optical_coordinates
from geometria import F, przesuniecie


def porownanie(kl, q):
    if not len(kl) or not len(q):
        raise ValueError('Brak próbek do kontroli geometrii')
    x, y, z = optical_coordinates(q['yaw'], q['pitch'])
    punkt = F * np.array([x, y]) / z
    elipsa = punkt + przesuniecie(*punkt, z)
    det = np.array([np.nanmedian(kl[k]) for k in ('du', 'dv')])
    blad = det - np.median(elipsa, axis=1)
    return dict(klatek=len(kl), du_px=blad[0], dv_px=blad[1],
                punkt_px=np.linalg.norm(det - np.median(punkt, axis=1)),
                elipsa_px=np.linalg.norm(blad), po_px=np.linalg.norm(blad + .5),
                rozstep_u_px=np.ptp(kl['du']), rozstep_v_px=np.ptp(kl['dv']))


def okna(f, s, d):
    start = d['ns'][0]
    _, idx = np.unique(s['ns'], return_index=True)
    s = s[idx]
    for nazwa, lo, hi in [('start', -300_000_000, 0), ('koniec', 11*10**9, 12*10**9)]:
        q = s[(s['ns'] >= start+lo) & (s['ns'] < start+hi)]
        # Badanie główne włącza klatkę z t = 12 s. Okno startowe kończy się przed decyzją.
        przed = f['ns'] < start if nazwa == 'start' else f['ns'] <= start + hi
        kl = f[(f['ns'] >= start+lo) & przed]
        yield nazwa, porownanie(kl, q)


def blok(path, b):
    frames, states, decisions, pose = [read(source(path, f'{key}_{b}.csv'))
                                       for key in ('obrazy', 'stany', 'decyzje', 'poza')]
    ticks = np.loadtxt(path / f'timer_{b}.txt', dtype=np.int64)
    if np.any(np.diff(ticks) <= 0) or len(decisions) != 28:
        raise ValueError('Nieciągły zegar lub niepełny blok')
    rows, geom = [], []
    for i, (a, age, phase) in enumerate(plan(b), 1):
        f, s, d = [x[x['proba'] == i] for x in (frames, states, decisions)]
        if any(not np.all((x['odchylenie_rad'] == a) & (x['wiek_ms'] == age))
               for x in (f, s, d)):
            raise ValueError('Etykiety inne niż w planie')
        initial = s[s['ns'] <= d['ns'][0]][-1]
        q0 = np.array([initial['yaw'], initial['pitch']])
        if np.linalg.norm(q0 - ([.010, .139] - a / np.sqrt(2))) > .0005:
            raise ValueError('Błędna pozycja początkowa')
        row, _, _ = trial(b, f, s, d)
        measures(row, f, s, d, pose, ticks, phase)
        for nazwa, dane in okna(f, s, d):
            geom.append(dict(blok=b, proba=i, rad=a, wiek_ms=age, okno=nazwa, **dane))
            if nazwa == 'koniec':
                np.testing.assert_allclose(dane['punkt_px'], row['projekcja_px'], atol=1e-8)
        e = np.array([d['du'][1], d['dv'][1]])
        j = np.searchsorted(f['ns'], d['ns'][1], side='right')
        kontrola = np.column_stack([f[k][j-1:j+1] for k in ('du','dv')])
        # Kontrola dodatkowa po pierwszym bloku. Ujemny iloczyn oznacza
        # kąt rozwarty między wektorami, niezależnie od długości błędu.
        row['du2'], row['dv2'] = e
        row['du_przed'], row['dv_przed'] = kontrola[0]
        row['du_po'], row['dv_po'] = kontrola[1]
        row['odwrotny_zwrot'] = int(np.all(kontrola @ e < 0))
        row['po2_konwencja_px'] = np.linalg.norm(e + .5)
        row['zmiana_progu'] = int((np.linalg.norm(e) <= 4) != (np.linalg.norm(e+.5) <= 4))
        row['trzecia_px'] = np.hypot(d['du'][2], d['dv'][2])
        row['wynik3'] = d['wynik'][2]
        rows.append(row)
    return rows, geom


def pary(rows):
    pairs = []
    for b in (1, 2, 3):
        for a in (.2, -.2):
            grupa = sorted((r for r in rows if r['blok'] == b and r['rad'] == a),
                           key=lambda r: r['wariant_ms'])
            if [r['wariant_ms'] for r in grupa] != [0, 200]:
                raise ValueError('Niepełna para')
            ref, old = grupa
            pairs.append(dict(blok=b, rad=a, nowy_s=ref['wejscie_s'], starszy_s=old['wejscie_s'],
                              roznica_s=old['wejscie_s'] - ref['wejscie_s'],
                              roznica_100ms_s=old['wejscie_100ms_s'] - ref['wejscie_100ms_s'],
                              roznica_gz_s=old['gz_wejscie_s'] - ref['gz_wejscie_s'],
                              polecenia_nowy=ref['publikacje'], polecenia_starszy=old['publikacje'],
                              odroczenie=int(old['rozbieznosc2'] == 1 and old['wynik2'] == 'pasmo')
                              if old['rozbieznosc2'] >= 0 else -1))
    return pairs


def odniesienie():
    """Próby, na których powstała hipoteza. Oddzielnie od nowej serii."""
    path = PRACA / 'faza' / 'seria_01'
    rows = []
    for b in (1, 2, 3):
        data = [read(source(path, f'{key}_{b}.csv')) for key in ('obrazy','stany','decyzje')]
        for i in range(1, 13):
            f,s,d = [x[x['proba']==i] for x in data]
            t = d['ns'][0] + 11*10**9
            q = s[(s['ns'] >= t) & (s['ns'] < t+10**9)]
            q = q[np.unique(q['ns'], return_index=True)[1]]
            kl = f[(f['ns'] >= t) & (f['ns'] <= t+10**9)]
            x,y,z = optical_coordinates(q['yaw'],q['pitch'])
            rows.append([np.median(kl[k])-np.median(F*w/z)
                         for k,w in zip(('du','dv'),(x,y))])
    print('Mediany składowych, 36 wcześniejszych prób [px]',np.median(rows,axis=0))


def main(path):
    odniesienie()
    rows, geo = [], []
    for b in (1, 2, 3):
        dane, pomiar = blok(path, b)
        rows.extend(dane)
        geo.extend(pomiar)
    pairs = pary(rows)
    save(path / 'proby.csv', rows)
    save(path / 'geometria.csv', geo)
    save(path / 'pary.csv', pairs)
    for k in ('klatki', 'brak', 'wyjscie', 'poza_faza', 'zmiana_progu'):
        print(k, sum(r[k] for r in rows))
    for a in (.2, -.2):
        print('Start', a, 'mediana różnic [s]',
              np.median([p['roznica_s'] for p in pairs if p['rad'] == a]))
        for okno in ('start', 'koniec'):
            grupa = [g for g in geo if g['rad'] == a and g['okno'] == okno]
            print(okno, {k: round(np.median([g[k] for g in grupa]), 5)
                         for k in ('du_px', 'dv_px', 'punkt_px', 'elipsa_px', 'po_px')})


if __name__ == '__main__':
    main(Path(sys.argv[1]))
