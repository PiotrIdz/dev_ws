"""Porównanie pełnych ruchów obu wersji. Wspólne kryterium z osi kamery."""
from pathlib import Path
import sys
import numpy as np
from plan_ab import plan_ab

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'faza'))
from ocena import angle, read, source, save, measures
from analiza import confirm


def sprawdz_decyzje(d, f, s, wersja):
    if len(d) != 7 or np.any(abs(np.diff(d['ns'])/1e9 - 1.8) > .05):
        raise ValueError('Niepełny cykl decyzji')
    if not np.all(d['wersja'] == wersja):
        raise ValueError('Wersja niezgodna z planem')
    if np.any(np.diff(f['ns']) <= 0) or np.any(np.diff(s['ns']) < 0):
        raise ValueError('Nieciągły zegar')
    wiek = (d['ns'] - d['obraz_ns'])/1e6
    if np.any(wiek < d['wiek_ms']) or np.any(wiek > d['wiek_ms'] + 150):
        raise ValueError('Niepoprawny wiek klatki')
    for r in d:
        if (r['cx'],r['cy']) != (640.,360.) or min(r['fx'],r['fy']) <= 0:
            raise ValueError('Niezgodna kalibracja')
        obraz = f[f['ns'] == r['obraz_ns']]
        stan = s[s['ns'] == r['stan_ns']]
        if len(obraz) != 1 or not np.any((stan['yaw']==r['yaw']) & (stan['pitch']==r['pitch'])):
            raise ValueError('Brak klatki lub stanu użytego przez sterownik')
        surowe = np.array([obraz['du'][0], obraz['dv'][0]])
        np.testing.assert_allclose(surowe, [r['du'], r['dv']], rtol=0, atol=1e-10)
        e = surowe + (.5 if wersja == 'B' else 0)
        np.testing.assert_allclose(e, [r['uzyte_du'],r['uzyte_dv']], rtol=0, atol=1e-10)
        wynik = 'brak' if not np.isfinite(e).all() else ('pasmo' if np.linalg.norm(e)<=4 else 'korekta')
        if r['wynik'] != wynik:
            raise ValueError('Niezgodna decyzja')
        if wynik == 'korekta':
            oczekiwane = [r['yaw'],r['pitch']] - np.arctan2(e, [r['fx'],r['fy']])
            np.testing.assert_allclose(oczekiwane, [r['zad_yaw'],r['zad_pitch']], rtol=0, atol=1e-10)
    return wiek


def odroczenie(wynik, przed, po, luka):
    if wynik == 'brak' or not np.isfinite([przed,po]).all() or luka > 2/30 or (przed<=4) != (po<=4):
        return -1
    return int(wynik == 'pasmo' and przed > 4)


def przebieg(pose, start):
    okno = pose[(pose['ns'] >= start) & (pose['ns'] <= start + 12000000000)]
    polozenie = np.column_stack([okno[k] for k in ('x','y','z')])
    os = np.column_stack([okno[k] for k in ('fx','fy','fz')])
    return (okno['ns']-start)/1e9, angle(os, [5.,-.35,1.25]-polozenie)


def blok(path, b):
    frames, states, decisions, pose = [read(source(path, f'{key}_{b}.csv'))
                                      for key in ('obrazy','stany','decyzje','poza')]
    ticks = np.loadtxt(path / f'timer_{b}.txt', dtype=np.int64)
    if len(decisions) != 28 or np.any(np.diff(ticks) <= 0):
        raise ValueError('Niekompletny blok')
    rows = []
    for i, (wersja, age) in enumerate(plan_ab(b),1):
        f,s,d = [x[x['proba']==i] for x in (frames,states,decisions)]
        if any(not np.all((x['odchylenie_rad']==.2) & (x['wiek_ms']==age)) for x in (f,s,d)):
            raise ValueError('Niezgodność z planem')
        wiek = sprawdz_decyzje(d,f,s,wersja)
        q0 = np.array([d['yaw'][0],d['pitch'][0]])
        if np.linalg.norm(q0 - (np.array([.010,.139])-.2/np.sqrt(2))) > .0005:
            raise ValueError('Pozycja początkowa poza tolerancją')
        t = (f['ns'] - d['ns'][0])/1e9
        if t[0] > -.3 or t[-1] < 12:
            raise ValueError('Brak pełnego okna obserwacji')
        mask = (t>=0) & (t<=12)
        # Obie trajektorie oceniam w tej samej konwencji, niezależnie od wersji.
        e = np.hypot(f['du']+.5, f['dv']+.5)
        et = e[mask]
        tt = t[mask]
        j = np.searchsorted(f['ns'], d['ns'][1], side='right')
        before, after = e[j-1:j+1]
        gap = (f['ns'][j] - f['ns'][j-1])/1e9
        used = np.hypot(d['uzyte_du'],d['uzyte_dv'])
        row = dict(blok=b, proba=i, wersja=wersja, min_ms=age,
                   wiek_min_ms=min(wiek), wiek_max_ms=max(wiek), wiek2_ms=wiek[1],
                   stan2_ms=(d['ns'][1]-d['stan_ns'][1])/1e6,
                   decyzja2_px=used[1], wynik2=d['wynik'][1], przed_px=before, po_px=after,
                   luka2_ms=gap*1000, odroczenie=odroczenie(d['wynik'][1],before,after,gap),
                   publikacje=sum(d['wynik']=='korekta'), klatki=len(tt),
                   brak=sum(~np.isfinite(et)), luka_ms=1000*max(np.diff(np.r_[0,tt,12])),
                   obraz_s=confirm(tt,et), obraz100_s=confirm(tt,et,.1))
        measures(row,f,s,d,pose,ticks,75)
        # Analiza uzupełniająca po pomiarze. Przeliczenie zdjęcia A a nowy ruch B.
        czas, kat = przebieg(pose, d['ns'][0])
        drugie = (d['ns'][1]-d['ns'][0])/1e9
        ruchy = (d['ns'][d['wynik']=='korekta']-d['ns'][0])/1e9
        row.update(klatka2_w_B_px=np.hypot(d['du'][1]+.5, d['dv'][1]+.5),
                   gz_decyzja2_mrad=np.interp(drugie, czas, kat),
                   polecenie2_s=ruchy[1] if len(ruchy)>1 else np.nan,
                   po_poleceniu2_s=row['gz_wejscie_s']-ruchy[1] if len(ruchy)>1 else np.nan)
        rows.append(row)
    return rows


def pary(rows):
    wyniki = []
    for b in (1,2,3):
        grupa = {(r['wersja'],r['min_ms']):r for r in rows if r['blok']==b}
        if len(grupa)!=4 or len(rows)!=12:
            raise ValueError('Niekompletne pary')
        for opis, klucz1, klucz2 in [
                ('B-A_0',('A',0),('B',0)), ('B-A_200',('A',200),('B',200)),
                ('200-0_A',('A',0),('A',200)), ('200-0_B',('B',0),('B',200))]:
            r, p = grupa[klucz1], grupa[klucz2]
            w = dict(blok=b, porownanie=opis, odjemna=p['proba'], odjemnik=r['proba'])
            for k in ('gz_wejscie_s','gz_koniec_mrad','obraz_s','obraz100_s','wiek2_ms','publikacje'):
                w[k] = p[k]-r[k]
            wyniki.append(w)
    return wyniki


def main(path):
    rows = [r for b in (1,2,3) for r in blok(path,b)]
    pairs = pary(rows)
    save(path/'proby.csv', rows)
    save(path/'pary.csv', pairs)
    for k in ('klatki','brak','poza_faza'):
        print(k, sum(r[k] for r in rows))
    for label in dict.fromkeys(p['porownanie'] for p in pairs):
        for k in ('gz_wejscie_s','gz_koniec_mrad','obraz_s','obraz100_s'):
            v = np.array([p[k] for p in pairs if p['porownanie']==label])
            print(label,k,np.round([np.min(v),np.median(v),np.max(v)],6))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
