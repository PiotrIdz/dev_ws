"""Niezależna kontrola klatek RGB i doboru wierszy z kompletu nagrań."""
from pathlib import Path
import cv2
import numpy as np
from klatki import validate
from analiza import read, save


def check(directory):
    base, obs = read(directory)
    frame = np.genfromtxt(directory/'obrazy.csv', delimiter=',', names=True, dtype=None)
    t = frame['odbior_ns']-int((directory/'komenda.txt').read_text())
    count = validate(directory,frame,t)
    if count != base['rgb']:
        raise ValueError('Niezgodna liczba obrazów')
    for row in obs:
        for key,lag in [('stary',row['odstep_ms']),('nowy',0)]:
            at = 1800000000+row['zmiana_ns']-lag*1000000
            idx = row[key]
            acquired = frame['zdjecie_ns'] - int((directory/'komenda.txt').read_text())
            allowed = (t <= 1800000000+row['zmiana_ns']) & (acquired <= at)
            if np.flatnonzero(allowed)[-1] != row[key+'_wg_zdjecia']:
                raise ValueError('Niezgodny wybór według nagłówka')
            if not (t[idx] <= at < t[idx+1]):
                raise ValueError('Nieprawidłowy wybór klatki')
    return dict(seria=directory.parent.name,proba=directory.name,klatki=count,
                wyborow=2*len(obs))


if __name__ == '__main__':
    cv2.setNumThreads(1)
    root = Path(__file__).parent
    records = []
    for path in sorted(root.glob('seria_0[1-4]/[0-5][AB]/komenda.txt')):
        records.append(check(path.parent))
        print(records[-1],flush=True)
    save(root/'kontrola_rgb.csv',records)
    print('Razem',sum(r['klatki'] for r in records))
