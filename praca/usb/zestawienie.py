"""Podsumowanie prób USB. Wszystkie podejścia pozostają widoczne w zestawieniu."""
import argparse
import csv
import json
from pathlib import Path
from statistics import median

from usb import ROOT, MODES, table


def report(root):
    attempts, groups = [], {}
    for trial in sorted(root.glob('*/wynik.csv')):
        meta = json.loads((trial.parent/'opis.json').read_text())
        with trial.open(encoding='utf8') as f:
            rows = list(csv.DictReader(f))
        if (len(rows)!=2 or {r['minimum_ms'] for r in rows} != {'200','300'}
                or any(r['tryb'] != meta['tryb'] or r['tryb'] not in MODES for r in rows)):
            raise ValueError(f'Niespójne dane w {trial}')
        device = (meta['kamera'],meta['szerokosc'],meta['wysokosc'],meta['opencv'])
        key = device, meta['tryb']
        valid = all(r['kontrola']=='OK' for r in rows)
        group = groups.setdefault(key,[])
        use = valid and len(group)<3
        if use:
            group.append({r['minimum_ms']:r for r in rows})
        for row in rows:
            attempts.append(dict(katalog=trial.parent.name, kamera=device[0],
                                 rozdzielczosc=f'{device[1]}x{device[2]}', opencv=device[3],
                                 uzyto=int(use), **row))
    if not attempts:
        raise ValueError(f'Brak wyników w {root}')
    table(root/'podejscia.csv', attempts)
    aggregate = []
    for device in sorted({k[0] for k in groups}):
        for mode in MODES:
            group = groups.get((device,mode),[])
            print(f'Kamera {device[0]}, {device[1]}x{device[2]}, {mode}: {len(group)}/3')
            for age in ['200','300']:
                pct = [float(trial[age]['niezgodne_proc']) for trial in group]
                aggregate.append(dict(kamera=device[0],rozdzielczosc=f'{device[1]}x{device[2]}',
                                     opencv=device[3],tryb=mode,minimum_ms=age,n=len(group),
                                     mediana_proc=median(pct) if len(group)==3 else '',
                                     min_proc=min(pct) if len(group)==3 else '',
                                     max_proc=max(pct) if len(group)==3 else ''))
    table(root/'zestawienie.csv',aggregate)
    return aggregate


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--katalog', type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        report(args.katalog)
    except ValueError as err:
        parser.error(str(err))
