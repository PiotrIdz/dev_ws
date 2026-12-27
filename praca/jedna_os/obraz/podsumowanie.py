"""Zestawienie serii jednoosiowej. Uruchamiać po zakończeniu rejestracji."""
from pathlib import Path
import numpy as np
from analiza import read, save
from powtorz import complete, repeat, ORDER


def collect(root):
    selected, all_rows, overview, gaps = [], [], [], []
    expected = set(repeat(root/'seria_03'))
    actual = {p.name for p in (root/'seria_04').glob('[0-5][AB]')}
    if expected != actual:
        raise ValueError(f'Powtórzenia, oczekiwane {expected}, odczytane {actual}')
    for series in sorted(root.glob('seria_0[1-4]')):
        bases, rows = [], []
        for folder in sorted(series.glob('[0-5][AB]')):
            base, trial = read(folder)
            bases.append(base)
            rows.extend(trial)
            start = int((folder/'komenda.txt').read_text())
            f = np.genfromtxt(folder/'obrazy.csv', delimiter=',', names=True, dtype=None)
            for label in ('zdjecie_ns','odbior_ns'):
                t = (f[label]-start)/1e6
                for i in np.flatnonzero(np.diff(t)>1000/15):
                    gaps.append(dict(seria=series.name,proba=folder.name,czas=label,
                                     od_ms=t[i],do_ms=t[i+1],luka_ms=t[i+1]-t[i],
                                     okno=int(t[i+1]>=-500 and t[i]<2400)))
        save(series/'proby.csv', bases)
        save(series/'porownania.csv', rows)
    save(root/'luki.csv',gaps)
    for block, order in enumerate(ORDER):
        ids = [str(block)+v for v in order]
        for num in ([3,4] if ids[0] in expected else [3]):
            paths = [root/f'seria_0{num}'/trial for trial in ids]
            pair = [read(p) for p in paths]
            ok = all(complete(b) for b, _ in pair)
            for path, (base, obs) in zip(paths, pair):
                row = dict(seria=num, **base, pelna_para=int(ok))
                for r in obs:
                    suffix = {0:'',-33333333:'_wcz',33333333:'_poz'}[r['zmiana_ns']]
                    key = str(r['odstep_ms'])
                    row['dx'+key+suffix] = r['roznica_px']
                    if not suffix:
                        row['proc'+key] = r['procent']
                        row['od_konca'+key+'_ms'] = -r['przed_koncem_ms']
                        row['dt'+key+'_ms'] = r['dt_zdjecie_ms']
                    if max(r['postoj1_px'],r['postoj2_px']) > 0:
                        print('Wahania na postoju',path,r)
                overview.append(row)
                if block:
                    if num == 3:
                        all_rows.append(row)
                    if ok:
                        selected.append(row)
    save(root/'zestawienie.csv',overview)
    if selected:
        save(root/'pelne.csv',selected)
    else:
        (root/'pelne.csv').write_text(','.join(overview[0])+'\n')
    for label, rows in [('Pierwsze podejścia',all_rows),('Kompletne bloki',selected)]:
        for mode in 'AB':
            group = [r for r in rows if r['proba'][1]==mode]
            print(label,mode,len(group))
            if not group:
                continue
            for key in ('zakres_px','dx200','dx300','proc200','proc300','dx200_wcz',
                        'dx200_poz','dx300_wcz','dx300_poz','od_konca200_ms',
                        'od_konca300_ms','dt200_ms','dt300_ms'):
                vals = [r[key] for r in group]
                print(key, np.round([min(vals),np.median(vals),max(vals)],4))


if __name__ == '__main__':
    collect(Path(__file__).parent)
