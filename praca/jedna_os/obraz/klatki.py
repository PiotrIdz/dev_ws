"""Bezstratny odczyt klatek z pomiaru i kontrola detekcji."""
import lzma
from pathlib import Path
import sys
from types import SimpleNamespace
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]/'src/rws_1/scripts'))
from camera_markers import marker_center


def decode(path):
    rgb = np.zeros((720, 1280, 3), np.uint8)
    with lzma.open(path, 'rb') as f:
        while tag := f.read(4):
            buf = f.read(rgb.size)
            if len(tag) != 4 or len(buf) != rgb.size:
                raise ValueError('Niepełny obraz')
            rgb ^= np.frombuffer(buf, np.uint8).reshape(rgb.shape)
            yield int.from_bytes(tag, 'little'), rgb.copy()


def validate(folder, frames, t, export=False):
    indices = []
    for i, rgb in decode(folder/'rgb.xz'):
        indices.append(i)
        msg = SimpleNamespace(data=rgb, width=1280, height=720, step=3840)
        xy = marker_center(msg, 'middle')
        if xy is None or tuple(xy) != (frames['x'][i], frames['y'][i]):
            raise ValueError(f'Niezgodna detekcja w wierszu {i}')
        if export:
            if not cv2.imwrite(str(folder/f'{i:04d}.png'), rgb[:, :, ::-1]):
                raise IOError('Brak zapisu PNG')
    if indices != np.flatnonzero((t >= -10**9) & (t <= 3*10**9)).tolist():
        raise ValueError('Niezgodne numery klatek')
    return len(indices)


if __name__ == '__main__':
    cv2.setNumThreads(1)
    directory = Path(sys.argv[1])
    data = np.genfromtxt(directory/'obrazy.csv', names=True, delimiter=',', dtype=None)
    ns = data['odbior_ns'] - int((directory/'komenda.txt').read_text())
    print(validate(directory, data, ns, '--png' in sys.argv))
