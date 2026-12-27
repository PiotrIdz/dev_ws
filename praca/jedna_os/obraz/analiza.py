"""Analiza dostępności obrazów, bez interpolacji i bez synchronizacji po ruchu."""
import argparse
import csv
from pathlib import Path
import numpy as np

SECOND = 10**9
GAP = SECOND/15
PHASE = [15, 15, 75, 45, 75, 15]


def last(t, at):
    i = np.searchsorted(t, at, side='right')-1
    if np.any(i < 0):
        raise ValueError('Brak klatki przed terminem')
    return i


def background(t, x, lo, hi, lag):
    inside = (t >= lo) & (t < hi)
    times, points = t[inside], x[inside]
    check = times[times >= times[0]+lag]
    return np.percentile(abs(points[last(times, check)]-points[last(times, check-lag)]), 95)


def read(folder):
    start = int((folder/'komenda.txt').read_text())
    def data(name):
        return np.genfromtxt(folder/name, delimiter=',', names=True, dtype=None)
    frames, states = data('obrazy.csv'), data('stany.csv')
    timer = np.loadtxt(folder/'timer.txt', dtype=np.int64)
    t = frames['odbior_ns']-start
    a = frames['zdjecie_ns']-start
    s = states['ns']-start
    x, y = frames['x'], frames['y']
    if (t[0] > -10*SECOND or t[-1] < 13*SECOND or s[0] > -10*SECOND or s[-1] < 13*SECOND
            or any(np.any(np.diff(z)<0) for z in (t,a,s,timer))
            or not np.isfinite([x,y]).all() or np.any(np.diff(a) == 0)):
        raise ValueError(f'{folder} braki lub nieuporządkowany czas')
    active = (s >= -10*SECOND) & (s < 13*SECOND)
    u = states['yaw']
    angles = [np.max(abs(u[(s >= -10*SECOND) & (s < 0)]+.090)),
              np.max(abs(u[(s >= 3*SECOND) & (s < 13*SECOND)]-.010)),
              np.max(abs(states['pitch'][active]-.139)),np.max(abs(states['fixed'][active]))]
    if max(angles) > .0005:
        raise ValueError(f'{folder} nieosiągnięte położenia {angles}')
    # Kontrola modelu pozycyjnego na nowym zapisie. Współczynnik 0,1 ustalono
    # w analizie archiwum. Nie dopasowujemy go do kolejnych przebiegów.
    begin = (t >= -10*SECOND) & (t < 0)
    end = (t >= 3*SECOND) & (t < 13*SECOND)
    span = abs(np.median(x[end])-np.median(x[begin]))
    ref = states['ref']
    first = s[(s>=0) & (ref > -.09+1e-6)][0]
    stop = s[(s>=0) & (ref >= .01-1e-8)][0]
    trial = folder.name
    if abs((stop-first)/SECOND - (1.5 if trial[1]=='A' else .75)) > .025 or span < 1:
        raise ValueError(f'{folder} zakres lub czas rampy')
    base = dict(proba=trial, faza_zad_ms=PHASE[int(trial[0])],
                faza_ms=(start-timer[last(timer,start)])/1e6,
                poczatek_ms=first/1e6,koniec_ms=stop/1e6,zakres_px=span,
                pion_px=abs(np.median(y[end])-np.median(y[begin])),
                blad_elewacji_urad=angles[2]*1e6,klatki=len(t))
    window = (s >= -SECOND//2) & (s < 2.4*SECOND)
    ts, r, q = s[window], ref[window], u[window]
    qhat = np.empty_like(q)
    qhat[0] = q[0]
    for i in range(1,len(q)):
        qhat[i] = qhat[i-1]+.1*(r[i]-qhat[i-1])
    middle = (r > -.050) & (r < -.010)
    speed = np.polyfit(ts[middle]/SECOND,r[middle],1)[0]
    k = np.flatnonzero(r >= .01-1e-8)[0]
    part = (ts >= first) & (ts <= stop+200_000_000)
    base['iloraz_ms'] = 1e3*np.median((r-q)[middle])/speed
    base['pozostalo_proc'] = 100*(.01-q[k+10])/(.01-q[k])
    base['dziesiec_ms'] = (ts[k+10]-ts[k])/1e6
    base['rms_urad'] = 1e6*np.mean((q-qhat)[part]**2)**.5
    # Dodatkowa diagnostyka po pilotażu. Nie zmienia kryterium ciągłości.
    picks = last(t, np.array([1500,1600,1800])*10**6)
    base['rozne_klatki'] = len(set(picks))
    base['termin_w_luce'] = int(np.sum((t[picks+1]-t[picks])>GAP))
    base['oczekiwanie_maks_ms'] = np.max(np.array([1500,1600,1800])-t[picks]/1e6)
    for label,z in [('zdjecia',a),('odbior',t)]:
        relevant = (z[1:]>=-SECOND//2)&(z[:-1]<2.4*SECOND)
        delta = np.diff(z)
        base[label+'_maks_ms'] = np.max(delta[relevant])/1e6
        base[label+'_luki'] = np.sum((delta>GAP)&relevant)
        base[label+'_poza'] = np.sum((delta>GAP)&~relevant)
    base['rgb'] = np.sum((t>=-SECOND)&(t<=3*SECOND))
    comparisons = []
    for lag in (200,300):
        pre, post = (background(t,x,l*SECOND,h*SECOND,lag*10**6)
                     for l,h in [(-10,0),(3,13)])
        for shift in (0,-33333333,33333333):
            at = 1800000000+shift
            i,j = last(t,np.array([at-lag*10**6,at]))
            diff = abs(x[j]-x[i])
            # Porównanie dodatkowe. Używamy tylko obrazów już odebranych do at.
            by_stamp = last(a[:j+1], at-lag*10**6)
            latest = last(a[:j+1], at)
            alt = abs(x[latest]-x[by_stamp])
            comparisons.append(dict(proba=trial,odstep_ms=lag,zmiana_ns=shift,
                stary=i,nowy=j,stary_wg_zdjecia=by_stamp,nowy_wg_zdjecia=latest,
                wg_zdjecia_px=alt,zmiana_metody_px=alt-diff,x_stary=x[i],x_nowy=x[j],roznica_px=diff,
                procent=100*diff/span,postoj1_px=pre,postoj2_px=post,
                odbior1_ms=t[i]/1e6,odbior2_ms=t[j]/1e6,zdjecie1_ms=a[i]/1e6,
                zdjecie2_ms=a[j]/1e6,dt_odbior_ms=(t[j]-t[i])/1e6,
                dt_zdjecie_ms=(a[j]-a[i])/1e6,przed_koncem_ms=(stop-a[i])/1e6))
    return base, comparisons


def save(name, rows):
    with name.open('w') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(v,7) if isinstance(v,float) else v for k,v in row.items()})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--zapisz', action='store_true')
    args = parser.parse_args()
    bases, rows = [], []
    for folder in sorted(args.folder.glob('[0-5][AB]')):
        if not (folder/'komenda.txt').exists():
            continue
        base, trials = read(folder)
        bases.append(base)
        rows.extend(trials)
        print(base['proba'], 'faza',base['faza_ms'],'rampa',base['poczatek_ms'],base['koniec_ms'],
              'luki',base['zdjecia_luki'],base['odbior_luki'],
              'różnice',[(round(r['roznica_px'],3),r['postoj1_px'],r['postoj2_px'])
                         for r in trials if not r['zmiana_ns']])
    if args.zapisz:
        save(args.folder/'proby.csv', bases)
        save(args.folder/'porownania.csv', rows)
