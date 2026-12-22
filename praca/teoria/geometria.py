"""Porównanie rzutu środka kuli i środka jej idealnej sylwetki."""
import csv
from pathlib import Path
import sys

import numpy as np

PRACA = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PRACA / 'opoznienia'))
from analiza import optical_coordinates, read

SERIA = PRACA / 'faza' / 'seria_01'
R = 0.12  # m, środkowy znacznik w camera_markers.sdf
F = 1108.7654  # px, jak w obliczeniu projekcja_px


def przesuniecie(du, dv, z, r=R):
    """Składowe różnicy w pikselach, od rzutu środka do środka elipsy."""
    if np.any(np.asarray(z) <= r):
        raise ValueError('Kula musi w całości leżeć przed kamerą')
    mnoznik = r**2 / (z**2 - r**2)
    return np.array([du * mnoznik, dv * mnoznik])


def pozycja_zerowa():
    with (PRACA.parent / 'camera_projection.csv').open() as plik:
        w = next(w for w in csv.DictReader(plik) if w['marker'] == 'middle')
    punkt, detekcja = (np.array([float(w[f'{typ}_{k}_px']) for k in 'uv'])
                       for typ in ('predicted', 'measured'))
    x, y, z = optical_coordinates(0., 0.)
    uv = punkt - [640, 360]
    # Rzut z pliku uwzględnia TF z chwili zdjęcia. Model zerowy daje jedynie
    # przybliżenie głębokości, więc wypisuję różnicę zamiast zakładać równość.
    print('Rzut z TF względem nominalnego [px]', uv - F * np.array([x, y]) / z)
    delta = przesuniecie(*uv, z)
    print('Położenie zerowe, składowe przesunięcia [px]', delta)
    print('Moduł przesunięcia [px]', np.linalg.norm(delta))
    for opis, s in [('punktu', punkt), ('środka elipsy', punkt + delta)]:
        print(f'Odległość detekcji od {opis} [px]', np.linalg.norm(detekcja - s))


def seria_glowna():
    wyniki = read(SERIA / 'proby.csv')
    roznice, przesuniecia = [], []
    for blok in (1, 2, 3):
        decyzje = read(SERIA / f'decyzje_{blok}.csv')
        stany = read(SERIA / f'stany_{blok}.csv.gz')
        obrazy = read(SERIA / f'obrazy_{blok}.csv.gz')
        _, indeksy = np.unique(stany['ns'], return_index=True)
        stany = stany[indeksy]
        for nr in range(1, 13):
            start = decyzje['ns'][decyzje['proba'] == nr][0]
            t1, t2 = start + 11_000_000_000, start + 12_000_000_000
            # Granice okien i mediany składowych jak w opoznienia/analiza.py.
            q = stany[(stany['ns'] >= t1) & (stany['ns'] < t2)]
            kl = obrazy[(obrazy['ns'] >= t1) & (obrazy['ns'] <= t2)]
            x, y, z = optical_coordinates(q['yaw'], q['pitch'])
            punkt = F * np.array([x, y]) / z
            delta = przesuniecie(*punkt, z)
            pomiar = np.array([np.nanmedian(kl[k]) for k in ('du', 'dv')])
            bledy = [np.linalg.norm(np.median(p, axis=1) - pomiar)
                     for p in (punkt, punkt + delta)]
            w = wyniki[(wyniki['blok'] == blok) & (wyniki['proba'] == nr)]
            np.testing.assert_allclose(bledy[0], w['projekcja_px'].item(), atol=1e-7, rtol=0)
            roznice.append(bledy)
            przesuniecia.append(np.max(np.linalg.norm(delta, axis=0)))
    print('Liczba prób', len(roznice))
    print('Największe przesunięcie w próbkach stanu [px]', max(przesuniecia))
    for opis, wartosci in zip(('punkt', 'środek elipsy'), np.array(roznice).T):
        print(f'Rozbieżność z detekcją, {opis} [px]', min(wartosci), max(wartosci))


if __name__ == '__main__':
    pozycja_zerowa()
    seria_glowna()
