"""Porównanie okresów z dzienników decyzji i z kierunku osi w Gazebo."""
from pathlib import Path
import sys
import numpy as np

from plan_okres import plan

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'faza'))
sys.path.insert(0, str(HERE.parent / 'dyskusja'))
from ocena import angle, source, save, read, confirm
from wejscia import entries, LIMIT

MS = 1_000_000


def check(ok, message):
    if not ok:
        raise ValueError(message)


def deferred(before, after, gap, second, third):
    if (gap > 2000/30 or not np.isfinite([before, after]).all()
            or (before <= 4) != (after <= 4)):
        return -1
    return int(before > 4 and second == 'pasmo' and third == 'korekta')


def block_rows(path, block):
    frames, states, decisions, pose = [read(source(path, f'{key}_{block}.csv'))
                                       for key in ('obrazy','stany','decyzje','poza')]
    ticks = np.loadtxt(path / f'timer_{block}.txt', dtype=np.int64)
    check(np.all(np.diff(ticks)>0), 'Zegar sterownika')
    check(len(decisions)==42, 'Liczba decyzji')
    for i, (period, age) in enumerate(plan(block), 1):
        f, s, d = [v[v['proba']==i] for v in (frames, states, decisions)]
        label = f'blok {block}, próba {i}'
        check(len(d)==7 and np.all(d['okres_ms']==period), label)
        for v in (f,s,d):
            check(len(v)>0 and np.all(v['wiek_ms']==age)
                  and np.all(v['odchylenie_rad']==.2), label)
        t0 = d['ns'][0]
        td = (d['ns']-t0)/MS
        dt = np.diff(td)
        late = td-np.arange(7)*period
        check(min(late)>=0 and min(dt)>0 and td[-1]<12000, label)
        real = (d['ns']-d['obraz_ns'])/MS
        check(np.all((real>=age)&(real<=age+150)), label)
        check(np.isin(d['stan_ns'],s['ns']).all(), label)
        tf = (f['ns']-t0)/MS
        check(tf[0]<=-300 and tf[-1]>=12000 and np.all(np.diff(tf)>0), label)
        dist = np.hypot(f['du'], f['dv'])
        pos = np.searchsorted(f['ns'],d['obraz_ns'])
        check(np.array_equal(f['ns'][pos],d['obraz_ns']), label)
        for field in ('du','dv'):
            check(np.array_equal(f[field][pos],d[field],equal_nan=True), label)
        status = np.where(np.isfinite(dist[pos]), np.where(dist[pos]>4,'korekta','pasmo'),'brak')
        check(np.array_equal(status,d['wynik']), label)
        pre = dist[(tf>=-300)&(tf<0)]
        check(len(pre)>0, label)
        win = (tf>=0)&(tf<=12000)
        image = confirm(tf[win]/1000, dist[win])
        j = np.searchsorted(tf, td[1], side='right')
        before, after = dist[j-1:j+1]
        gap = tf[j]-tf[j-1]
        flag = deferred(before,after,gap,*status[1:3])
        tick = np.searchsorted(ticks,t0,side='right')
        check(0<tick<len(ticks), label)
        phase = (t0-ticks[tick-1])/MS
        p = pose[(pose['ns']>=t0)&(pose['ns']<=t0+12000*MS)]
        t = p['ns']-t0
        xyz = np.column_stack([p[k] for k in ('x','y','z')])
        axis = np.column_stack([p[k] for k in ('fx','fy','fz')])
        err = angle(axis, [5.,-.35,1.25]-xyz)
        check(np.all(np.isfinite(err)) and np.allclose(np.linalg.norm(axis,axis=1),1), label)
        first, entry, last, _ = entries(t, err<=1000*LIMIT)
        def as_ms(x):
            return x/MS if x is not None else np.nan
        k = np.searchsorted(t,d['ns'][1]-t0,side='right')-1
        yield dict(blok=block,proba=i,okres_ms=period,minimum_ms=age,
                   faza_ms=phase,do_cyklu_ms=(ticks[tick]-t0)/MS,poza_faza=int(abs(phase-15)>10),
                   odchylka_max_ms=max(late),poza_terminem=int(max(late)>10),
                   min_odstep_ms=min(dt),max_odstep_ms=max(dt),statyczne_px=np.ptp(pre),
                   klatki=int(win.sum()),braki=int((~np.isfinite(dist[win])).sum()),
                   luka_max_ms=max(np.diff(tf[win])),decyzja2_ms=td[1],zdjecie2_ms=tf[pos[1]],
                   wiek2_ms=real[1],wybrana_px=dist[pos[1]],przed_px=before,po_px=after,
                   luka2_ms=gap,wynik2=status[1],odroczenie=flag,polecenia=int(sum(status=='korekta')),
                   decyzja7=status[-1],os2_mrad=err[k],pierwszy_ms=as_ms(first),
                   os_ms=as_ms(entry),ostatni_ms=as_ms(last),obraz_ms=image*1000,
                   koniec_mrad=np.median(err[t>=11000*MS]),ostatnia_px=dist[win][-1])


def pairs(rows):
    for period in (1700,1800,1900):
        for block in (1,2,3):
            group = sorted((r for r in rows if r['blok']==block and r['okres_ms']==period),
                           key=lambda r:r['minimum_ms'])
            check([r['minimum_ms'] for r in group]==[0,200], 'Niepełna para')
            a,b = group
            row = dict(okres_ms=period,blok=block,ref=a['proba'],starsza=b['proba'],
                       czas_ref_ms=a['os_ms'],czas_starsza_ms=b['os_ms'])
            for key in ('os_ms','ostatni_ms','pierwszy_ms','obraz_ms','wiek2_ms','koniec_mrad'):
                row['roznica_'+key] = b[key]-a[key]
            row.update(polecenia_ref=a['polecenia'],polecenia_starsza=b['polecenia'],
                       odroczenie_ref=a['odroczenie'],odroczenie_starsza=b['odroczenie'])
            yield row


def summary(data):
    for period in (1700,1800,1900):
        group = [r for r in data if r['okres_ms']==period]
        row = dict(okres_ms=period)
        for key in ('os_ms','obraz_ms','koniec_mrad'):
            v = np.array([r['roznica_'+key] for r in group])
            known = v[np.isfinite(v)]
            row['n_'+key] = len(known)
            for name, f in [('min',np.min),('mediana',np.median),('max',np.max)]:
                row[name+'_'+key] = f(known) if len(known) else np.nan
        yield row


def main(folder):
    rows = [r for b in (1,2,3) for r in block_rows(folder,b)]
    data = list(pairs(rows))
    table = list(summary(data))
    save(folder/'proby.csv',rows)
    save(folder/'pary.csv',data)
    save(folder/'zestawienie.csv',table)
    for result in table:
        print(result)


if __name__ == '__main__':
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE/'seria_01')
