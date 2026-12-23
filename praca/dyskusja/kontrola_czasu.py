"""Ocena tych samych trajektorii po zmianie początku współrzędnych obrazu."""
from pathlib import Path
import csv
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'opoznienia'))
from analiza import confirm, read


def czasy(f, d):
    czas = (f['ns'] - d['ns'][0]) / 1e9
    okno = (czas >= 0) & (czas <= 12)
    t = czas[okno]
    u, v = f['du'][okno], f['dv'][okno]
    if len(d) != 7 or not np.all(np.diff(t) > 0) or not np.isfinite(u+v).all():
        raise ValueError('Niepełny zapis próby')
    return [confirm(t, np.hypot(u + k, v + k), limit)
            for k, limit in [(0, 2/30), (.5, 2/30), (.5, .1)]]


def porownaj(nazwa, folder, prog):
    path = HERE.parent / folder
    wyniki = read(path / 'proby.csv')
    for b in (1, 2, 3):
        frames = read(path / f'obrazy_{b}.csv.gz')
        decyzje = read(path / f'decyzje_{b}.csv')
        pary = {}
        for r in wyniki[wyniki['blok'] == b]:
            i = r['proba']
            f, d = (x[x['proba'] == i] for x in (frames, decyzje))
            t = czasy(f, d)
            np.testing.assert_allclose(t[0], r['wejscie_s'], atol=1e-8, rtol=0)
            key = (r['rad'], r['faza_ms'], r['wariant_ms'])
            e = np.array([d['du'][1], d['dv'][1]])
            rho, po = np.linalg.norm(e), np.linalg.norm(e+.5)
            if (rho <= 4) != (d['wynik'][1] == 'pasmo'):
                raise ValueError('Niezgodność z zapisaną decyzją')
            prog.append([nazwa, b, i, *key, round(rho, 8), round(po, 8),
                         int((rho <= 4) != (po <= 4))])
            if key in pary:
                raise ValueError('Powtórzony warunek w obrębie bloku')
            pary[key] = (i, np.array([*t, r['gz_wejscie_s'], r['gz_koniec_mrad']]))
        for (a, faza, wiek), (i, wynik) in sorted(pary.items()):
            if wiek == 0:
                continue
            j, ref = pary[a, faza, 0]
            yield [nazwa, b, a, faza, wiek, j, i, *np.round(wynik - ref, 8)]


def main():
    prog = []
    rows = [*porownaj('glowna', 'faza/seria_01', prog),
            *porownaj('weryfikacja', 'weryfikacja/seria_02', prog)]
    if len(prog) != 48 or len(rows) != 30 or not np.isfinite([r[7:] for r in rows]).all():
        raise ValueError('Sprawdź kompletność par i potwierdzenia centrowania')
    with (HERE / 'roznice.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(('seria blok rad faza_ms wiek_ms proba_ref proba_starsza '
                         'obraz_s po_przeliczeniu_s po_przeliczeniu_100ms_s '
                         'os_gz_s kat_koncowy_mrad').split())
        writer.writerows(rows)
    with (HERE / 'prog.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(('seria blok proba rad faza_ms wiek_ms pierwotny_px '
                         'po_przeliczeniu_px zmiana_strony').split())
        writer.writerows(prog)


if __name__ == '__main__':
    main()
