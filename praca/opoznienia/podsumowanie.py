"""Opisowe zestawienie bloków. Bez traktowania klatek jak powtórzeń."""
import csv
from pathlib import Path
import sys
import numpy as np

from analiza import read


def summary(path):
    data = read(path / 'wyniki.csv')
    if len(data) != 18:
        raise ValueError('Potrzeba trzech kompletnych bloków')
    with (path / 'warunki.csv').open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['rad', 'wariant_ms', 'min_wiek_ms', 'max_wiek_ms',
                         'potwierdzone', 'mediana_s', 'min_s', 'max_s', 'mediana_100ms_s',
                         'mediana_publikacji', 'rozbieznosci_2', 'niepewne_2',
                         'mediana_koniec_px', 'mediana_koniec_mrad'])
        for angle in (.1,.2):
            for age in (0,200,300):
                group = data[(data['rad']==angle) & (data['wariant_ms']==age)]
                if sorted(group['blok']) != [1,2,3]:
                    raise ValueError('Błąd bloków')
                t = group['wejscie_s']
                values = [angle, age, min(group['min_ms']), max(group['max_ms']),
                          sum(np.isfinite(t)), np.median(t), np.min(t), np.max(t),
                          np.median(group['wejscie_100ms_s']), np.median(group['publikacje']),
                          sum(group['rozbieznosc2']==1), sum(group['rozbieznosc2']==-1),
                          np.median(group['koniec_px']), np.median(group['koniec_mrad'])]
                writer.writerow([round(x,4) for x in values])
    for key in ('klatki','brak','wyjscie'):
        print(key, sum(data[key]))
    print('Zmiana po rozluźnieniu limitu luk', sum(data['wejscie_s'] != data['wejscie_100ms_s']))


if __name__ == '__main__':
    summary(Path(sys.argv[1]))
