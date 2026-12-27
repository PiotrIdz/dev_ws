"""Porównanie wyboru klatek na tym samym nagraniu. Bez sterowania napędem."""
import argparse
import csv
import json
import os
import time
from pathlib import Path

import cv2
import numpy as np

W, H = 400, 320
BAND = 4
NS = 1_000_000_000
MAX_GAP = 2 * NS // 30
MODES = ('postoj', 'lewo', 'prawo')
ROOT = Path(__file__).resolve().parents[3] / 'Pomiary_USB'


def locate(gray):
    """Jeden ciemny krążek na jasnym tle, współrzędne względem środka ROI."""
    if gray.shape != (H, W):
        raise ValueError('Niezgodny rozmiar wycinka')
    mask = cv2.inRange(gray, 0, 90)
    n, _, stats, centers = cv2.connectedComponentsWithStats(mask)
    candidates = []
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if x == 0 or y == 0 or x+w == W or y+h == H:
            continue
        if not (24 <= min(w, h) <= max(w, h) <= 120 and min(w, h)/max(w, h) >= .8):
            continue
        if .60 <= area/(w*h) <= .90:
            candidates.append(centers[i] - [(W-1)/2, (H-1)/2])
    return candidates[0] if len(candidates) == 1 else np.full(2, np.nan)


def compare(t, xy, age_ms):
    """Porównanie w oknie [1,5) s. Pary po obu stronach luk są pomijane."""
    t = np.asarray(t, dtype=np.int64)
    xy = np.asarray(xy, dtype=float)
    if (len(t) < 2 or t[0] != 0 or t[-1] < 6*NS or np.any(np.diff(t) <= 0)
            or xy.shape != (len(t), 2)):
        raise ValueError('Niepełny zapis lub błędna kolejność czasu')
    i = np.flatnonzero((t >= NS) & (t < 5*NS))
    j = np.searchsorted(t, t[i] - age_ms*1_000_000, side='right') - 1
    gaps = np.r_[0, np.cumsum(np.diff(t) > MAX_GAP)]
    invalid = np.r_[0, np.cumsum(~np.isfinite(xy).all(axis=1))]
    valid = (j >= 0) & (gaps[i] == gaps[j]) & (invalid[i+1] == invalid[j])
    r = np.linalg.norm(xy, axis=1)
    for a, b, good in zip(i, j, valid):
        label = 'brak'
        if good:
            if r[a] <= BAND < r[b]:
                label = 'starsza_poza'
            elif r[b] <= BAND < r[a]:
                label = 'starsza_w_pasmie'
            else:
                label = 'zgodne'
        yield dict(minimum_ms=age_ms, teraz=int(a), wczesniej=int(b),
                   roznica_ms=(t[a]-t[b])/1e6, teraz_px=r[a], wczesniej_px=r[b],
                   przesuniecie_px=float(np.linalg.norm(xy[a]-xy[b])), ocena=label)


def table(file, rows):
    with file.open('w', newline='', encoding='utf8') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def analyze(path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    meta = json.loads((path/'opis.json').read_text())
    t = np.load(path/'czas_ns.npy', allow_pickle=False)
    frames = np.load(path/'wycinki.npy', allow_pickle=False)
    if len(frames) != len(t):
        raise ValueError('Liczba obrazów nie zgadza się z liczbą znaczników czasu')
    xy = np.array([locate(frame) for frame in frames])
    r = np.linalg.norm(xy, axis=1)
    for_csv = [dict(nr=i, czas_ns=int(ns), x_px=x, y_px=y, r_px=r[i])
               for i, (ns, (x, y)) in enumerate(zip(t, xy))]
    runs = [list(compare(t, xy, ms)) for ms in (200, 300)]
    if not runs[0]:
        raise ValueError('Brak klatek w oknie oceny')
    table(path/'klatki.csv', for_csv)
    table(path/'pary.csv', runs[0]+runs[1])
    warnings = []
    def check(ok, msg):
        if not ok:
            warnings.append(msg)
    check(np.isfinite(r).mean() >= .95, 'Detekcja poniżej 95%')
    check(np.median(np.diff(t)) <= 50_000_000, 'Mediana odstępu powyżej 50 ms')
    check(np.diff(t).max() <= 100_000_000, 'Przerwa powyżej 100 ms')
    start = r[(t >= NS) & (t < 2*NS)]
    check(len(start) and np.mean(start <= BAND) >= .9, 'Niestabilny początek w paśmie')
    end = xy[(t >= 4*NS) & (t < 5*NS)]
    mode = meta['tryb']
    if mode not in MODES:
        raise ValueError('Nieznany rodzaj ruchu')
    if mode == 'postoj':
        check(len(end) and np.isfinite(end).any() and np.linalg.norm(np.nanmedian(end, axis=0)) <= 10,
              'Duże przesunięcie pod koniec postoju')
    else:
        sign = -1 if mode == 'lewo' else 1
        check(len(end) and np.isfinite(end).any() and 30 <= sign*np.nanmedian(end[:, 0]) <= 70
              and abs(np.nanmedian(end[:, 1])) <= 12, 'Sprawdź kierunek i koniec ruchu')
    summary = []
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.plot(t/NS, r, color='black', label='Bieżąca klatka', lw=1.5)
    for pairs, color, line in zip(runs, ['#385883', '#9c4a26'], ['--', ':']):
        age = pairs[0]['minimum_ms']
        good = [p for p in pairs if p['ocena'] != 'brak']
        n = len(good)
        check(n >= .9*len(pairs), f'Mniej niż 90% par dla {age} ms')
        outside = sum(p['ocena'] == 'starsza_poza' for p in good)
        inside = sum(p['ocena'] == 'starsza_w_pasmie' for p in good)
        summary.append(dict(tryb=mode, minimum_ms=age, wszystkie=len(pairs), poprawne=n,
                            starsza_poza=outside, starsza_w_pasmie=inside,
                            niezgodne_proc=round(100*(outside+inside)/n, 2) if n else '',
                            mediana_odstepu_ms=round(np.median([p['roznica_ms'] for p in good]), 2) if n else '',
                            p95_przesuniecia_px=round(np.percentile([p['przesuniecie_px'] for p in good], 95), 3) if n else ''))
        ax.plot([t[p['teraz']]/NS for p in pairs],
                [p['wczesniej_px'] if p['ocena']!='brak' else np.nan for p in pairs],
                color=color, ls=line, label=f'Minimum {age} ms')
    ax.axhline(BAND, color='.4', lw=.8, ls='-.', label='Próg 4 px')
    ax.set(xlabel='Czas od odbioru pierwszej klatki [s]', ylabel='Odległość od środka kadru [px]',
           xlim=(0, 6), ylim=(0, max(8, np.nanmax(np.r_[r, 0])*1.15)))
    ax.legend(loc='upper left', ncol=2, fontsize=8)
    fig.tight_layout()
    fig.savefig(path/'przebieg.png', dpi=180)
    plt.close(fig)
    status = ' | '.join(warnings) if warnings else 'OK'
    for row in summary:
        row['detekcja_proc'] = round(np.mean(np.isfinite(r))*100, 2)
        row['mediana_kroku_ms'] = round(np.median(np.diff(t))/1e6, 3)
        row['najdluzszy_krok_ms'] = round(np.max(np.diff(t))/1e6, 3)
        row['kontrola'] = status
        print(row)
    table(path/'wynik.csv', summary)
    print(path)
    return summary


def record(index, root):
    cap = cv2.VideoCapture(index, cv2.CAP_V4L2)
    if not cap.isOpened():
        raise RuntimeError(f'Nie mogę otworzyć /dev/video{index}. Sprawdź numer i zamknij inne programy z kamerą.')
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
    for prop, val in [(cv2.CAP_PROP_FRAME_WIDTH,1280), (cv2.CAP_PROP_FRAME_HEIGHT,720),
                      (cv2.CAP_PROP_FPS,30), (cv2.CAP_PROP_BUFFERSIZE,1)]:
        cap.set(prop,val)
    frames, stamps = [], []
    mode = None
    prepared = 0
    try:
        while True:
            ok, frame = cap.read()
            now = time.monotonic_ns()
            if not ok:
                raise RuntimeError('Brak obrazu z kamery')
            h, w = frame.shape[:2]
            if stamps and (w, h) != size:
                raise RuntimeError('Rozdzielczość zmieniła się podczas rejestracji')
            size = w, h
            if h < H or w < W or h%2 or w%2:
                raise ValueError('Wymagany parzysty rozmiar co najmniej 400 × 320 px')
            roi = frame[(h-H)//2:(h+H)//2,(w-W)//2:(w+W)//2]
            gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
            if mode and now >= prepared:
                frames.append(gray)
                stamps.append(now)
            elapsed = (now-stamps[0])/NS if stamps else 0
            if elapsed >= 6:
                break
            xy = locate(gray)
            radius = np.linalg.norm(xy)
            show = cv2.resize(roi, (W*2,H*2), interpolation=cv2.INTER_NEAREST)
            dot = (0, 190, 0) if radius <= BAND else (0, 100, 255)
            cv2.circle(show,(W,H),8,dot,1)
            for x in (W-100,W+100):
                cv2.drawMarker(show,(x,H),(200,110,0),cv2.MARKER_CROSS,18,2)
            if np.isfinite(radius):
                cv2.drawMarker(show,tuple(np.rint([W,H]+2*xy).astype(int)),dot,cv2.MARKER_CROSS,10,1)
            label = '1 postoj    2 w lewo    3 w prawo    Q wyjscie'
            if mode:
                label = mode.upper()+' / '
                if now < prepared:
                    label += 'Start za %.1f s' % ((prepared-now)/NS)
                elif elapsed < 2 or elapsed >= 4 or mode == 'postoj':
                    label += 'TRZYMAJ'
                else:
                    label += 'PRZESUN OBRAZ KOLA DO KRZYZYKA'
                label += '  %.1f s' % elapsed
            cv2.rectangle(show, (0,0), (2*W,76), (25,25,25), -1)
            for y, msg in [(29,label),(62,f'{w}x{h}    '+(f'x={xy[0]:+.1f} y={xy[1]:+.1f} r={radius:.1f} px'
                                          if np.isfinite(radius) else 'BRAK JEDNEGO KOLA'))]:
                cv2.putText(show,msg,(15,y),cv2.FONT_HERSHEY_SIMPLEX,.65,(245,245,245),1,cv2.LINE_AA)
            cv2.imshow('Kamera USB | wycinek 400 x 320 | podglad 2x',show)
            key = cv2.waitKey(1) & 255
            if key in (27,ord('q')):
                return
            if key in (49,50,51) and not mode and radius <= BAND:
                mode = MODES[key-49]
                prepared = now + 2*NS
    finally:
        cap.release()
        cv2.destroyAllWindows()
    path = root / (time.strftime('%Y%m%d_%H%M%S')+'_'+mode)
    path.mkdir(parents=True, exist_ok=False)
    np.save(path/'czas_ns.npy',np.array(stamps, dtype=np.int64)-stamps[0])
    np.save(path/'wycinki.npy',np.stack(frames))
    meta = dict(tryb=mode, kamera=index, szerokosc=w, wysokosc=h, opencv=cv2.__version__,
                czas='monotonic_ns po read', prog_px=BAND, zakres_szary=[0,90])
    (path/'opis.json').write_text(json.dumps(meta,indent=2)+'\n')
    analyze(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kamera', type=int, default=0)
    parser.add_argument('--katalog', type=Path, default=ROOT)
    parser.add_argument('--analiza', type=Path)
    p = parser.parse_args()
    cv2.setNumThreads(1)
    if p.analiza:
        analyze(p.analiza)
    else:
        if not (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')):
            parser.error('Podgląd wymaga sesji graficznej.')
        try:
            record(p.kamera, p.katalog)
        except RuntimeError as err:
            parser.error(str(err))
