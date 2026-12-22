"""Analiza dodatkowa, zaplanowana po obejrzeniu części danych."""
from pathlib import Path
import sys
import numpy as np
from ocena import read, source, save


def evaluate(path):
    rows = []
    for b in (1,2,3):
        frames = read(source(path, f'obrazy_{b}.csv'))
        decisions = read(path / f'decyzje_{b}.csv')
        for r in read(path/'proby.csv'):
            if r['blok'] != b:
                continue
            i = r['proba']
            f = frames[frames['proba']==i]
            d = decisions[decisions['proba']==i][1]
            j = np.searchsorted(f['ns'],d['ns'],side='right')
            gap = (f['ns'][j]-f['ns'][j-1])/1e6
            delta = [np.interp(d['ns'],f['ns'],f[key])-d[key] for key in ('du','dv')]
            rows.append(dict(blok=b, proba=i, wiek_ms=r['wiek2_ms'], obrot_mrad=r['obrot2_mrad'],
                             luka_ms=gap, przesuniecie_px=np.hypot(*delta)))
    save(path/'kontrola.csv', rows)
    # Jeden model liniowy z wyrazem wolnym na zmienną, ta sama obserwacja testowa.
    # Uczymy na dwóch blokach i sprawdzamy na pozostałym.
    data = read(path/'kontrola.csv')
    if not np.all(np.isfinite(data['przesuniecie_px'])):
        raise ValueError('Brak detekcji na klatce kontrolnej')
    result = []
    for name in ('wiek_ms','obrot_mrad'):
        for block in (1,2,3):
            test = data['blok']==block
            x, y = data[name], data['przesuniecie_px']
            model = np.polyfit(x[~test],y[~test],1)
            residual = np.polyval(model,x[test])-y[test]
            result.append(dict(zmienna=name, blok_testowy=block,
                               mae_px=np.mean(abs(residual)), rmse_px=np.sqrt(np.mean(residual**2))))
    save(path/'porownanie.csv',result)


if __name__ == '__main__':
    evaluate(Path(sys.argv[1]))
