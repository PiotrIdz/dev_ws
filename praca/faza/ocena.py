"""Porównanie bloków oraz niezależna od detektora ocena osi kamery w Gazebo."""
import csv
from pathlib import Path
import random
import sys

import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'opoznienia'))
from analiza import read, trial, optical_error, confirm


def source(path, name):
    file = path / name
    return file if file.exists() else file.with_suffix(file.suffix + '.gz')


def angle(a, b):
    """Kąt wektorów w mrad. Nie wymaga normalizacji wektora do znacznika."""
    return 1000*np.arctan2(np.linalg.norm(np.cross(a,b), axis=-1), np.sum(a*b, axis=-1))


def schedule(block):
    order = [(.1,0),(.2,200),(.1,300),(.2,0),(.1,200),(.2,300)]
    conditions = [(a,w,phase) for a,w in order for phase in (15,75)]
    random.Random(800+block).shuffle(conditions)
    return conditions


def measures(row, f, s, d, pose, ticks, nominal):
    start = d['ns'][0]
    prev = np.searchsorted(ticks, start, side='right')-1
    if prev < 0 or prev+1 >= len(ticks):
        raise ValueError('Brak zegara wokół decyzji')
    phase = (start-ticks[prev])/1e6
    pre = f[(f['ns'] >= start-300000000) & (f['ns'] < start)]
    if not len(pre):
        raise ValueError('Brak kontroli statycznej')
    p = pose[(pose['ns'] >= start) & (pose['ns'] <= start+12000000000)]
    t = (p['ns']-start)/1e9
    if t[0] > .005 or t[-1] < 11.995 or np.any(np.diff(p['ns']) != 5000000):
        raise ValueError('Nieciągły zapis pozy')
    position = np.column_stack([p[x] for x in ('x','y','z')])
    axis = np.column_stack([p[x] for x in ('fx','fy','fz')])
    if not np.allclose(np.linalg.norm(axis,axis=1), 1., atol=1e-8, rtol=0):
        raise ValueError('Niepoprawny wektor osi kamery')
    error = angle(axis, np.array([5.,-.35,1.25])-position)
    stamps, idx = np.unique(s['ns'], return_index=True)
    valid = (p['ns'] >= stamps[0]) & (p['ns'] <= stamps[-1])
    yaw, pitch = (np.interp(p['ns'], stamps, s[key][idx]) for key in ('yaw','pitch'))
    predicted = np.column_stack([np.cos(yaw)*np.cos(pitch), np.sin(yaw)*np.cos(pitch),
                                 np.sin(pitch)])
    mismatch = angle(axis,predicted)
    tail = (t >= 11) & valid
    move = (t < 1.8) & valid
    # Sprawdzenie kierunku względem środka znacznika w chwili obrazu i decyzji.
    when = [d['obraz_ns'][1], d['ns'][1]]
    if when[0] < p['ns'][0] or when[1] > p['ns'][-1]:
        raise ValueError('Brak pokrycia czasowego')
    pair = np.column_stack([np.interp(when,p['ns'],a) for a in axis.T])
    # Kąt równoważny promieniowi 4 px. Pomocnicza miara geometryczna.
    geo_entry = confirm(t, 1108.7654*np.tan(error/1000))
    row.update(faza_ms=nominal, zmierzona_ms=phase, poza_faza=int(abs(phase-nominal)>10),
               do_cyklu_ms=(ticks[prev+1]-start)/1e6,
               klatka_start_ms=(start-pre['ns'][-1])/1e6,
               klatki_statyczne=len(pre), rozstep_px=np.ptp(np.hypot(pre['du'],pre['dv'])),
               obrot2_mrad=angle(pair[0],pair[1]), gz_start_mrad=error[0],
               gz_koniec_mrad=np.median(error[tail]), gz_wejscie_s=geo_entry,
               os_ruch_p95_mrad=np.percentile(mismatch[move],95),
               os_ruch_max_mrad=max(mismatch[move]), os_koniec_max_mrad=max(mismatch[tail]),
               kat_roznica_mrad=np.median(abs(error[tail]-optical_error(yaw[tail],pitch[tail]))))
    return row


def block_rows(path, block, count=12):
    f,s,d,p = [read(source(path, f'{key}_{block}.csv')) for key in
               ('obrazy','stany','decyzje','poza')]
    ticks = np.loadtxt(source(path, f'timer_{block}.txt'), dtype=np.int64)
    if np.any(np.diff(ticks) <= 0):
        raise ValueError('Cofnięcie czasu sterownika')
    if count == 12 and len(d) != 84:
        raise ValueError('Niepełny blok decyzji')
    rows = []
    for i,(a,w,phase) in enumerate(schedule(block)[:count],1):
        frames, states, decisions = [x[x['proba']==i] for x in (f,s,d)]
        if any(not np.all((x['odchylenie_rad']==a) & (x['wiek_ms']==w))
               for x in (frames,states,decisions)):
            raise ValueError('Niezgodność z planem')
        result, _, _ = trial(block, frames, states, decisions)
        rows.append(measures(result,frames,states,decisions,p,ticks,phase))
    return rows


def save(path, rows):
    with path.open('w',newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(v,8) if isinstance(v,(float,np.floating)) else v
                             for k,v in row.items()})


def summarize(rows):
    results = []
    for a in (.1,.2):
        for phase in (15,75):
            for age in (0,200,300):
                group = [r for r in rows if r['rad']==a and r['faza_ms']==phase
                         and r['wariant_ms']==age]
                if [r['blok'] for r in group] != [1,2,3]:
                    raise ValueError('Niekompletna grupa')
                def values(key):
                    return np.array([r[key] for r in group])
                times = values('wejscie_s')
                if age == 0:
                    base = times
                diff = times-base
                results.append(dict(rad=a, faza_ms=phase, wiek_ms=age,
                    potwierdzone=sum(np.isfinite(times)), mediana_s=np.median(times),
                    min_s=min(times), max_s=max(times), para_s=np.median(diff),
                    para_min_s=np.min(diff), para_max_s=np.max(diff),
                    mediana_100ms_s=np.median(values('wejscie_100ms_s')),
                    rozbieznosci=sum(values('rozbieznosc2')==1),
                    niepewne=sum(values('rozbieznosc2')==-1),
                    publikacje=np.median(values('publikacje')),
                    gz_koniec_mrad=np.median(values('gz_koniec_mrad')),
                    gz_obrot2_mrad=np.median(values('obrot2_mrad'))))
    return results


def main(path):
    rows = [r for block in (1,2,3) for r in block_rows(path,block)]
    save(path/'proby.csv', rows)
    save(path/'warunki.csv', summarize(rows))
    for k in ('klatki','brak','wyjscie','poza_faza'):
        print(k,sum(r[k] for r in rows))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
