"""Powtarzalność detekcji na jednej klatce z Gazebo."""
import csv
from pathlib import Path
import sys
from types import SimpleNamespace

import cv2
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'src/rws_1/scripts'))
from camera_markers import COLORS, marker_center


def detect(rgb):
    height, width, _ = rgb.shape
    image = SimpleNamespace(data=rgb.data, height=height, width=width, step=rgb.strides[0])
    return {key: marker_center(image, key) for key in COLORS}


def run():
    cv2.setNumThreads(1)
    original = cv2.cvtColor(cv2.imread(str(HERE / 'klatka.png')), cv2.COLOR_BGR2RGB)
    reference = detect(original)
    if any(point is None for point in reference.values()):
        raise RuntimeError('Brak znacznika na obrazie odniesienia')
    levels = (0, 15, 30, 45, 60)
    labels = ['Różowy', 'Turkusowy', 'Żółty']
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.6), sharey=True)
    with (HERE / 'proby.csv').open('w', newline='') as raw, (HERE / 'wyniki.csv').open('w', newline='') as stats:
        rows, summary = csv.writer(raw), csv.writer(stats)
        rows.writerow(['blur_px', 'noise_sd', 'seed', 'marker', 'u_px', 'v_px', 'shift_px'])
        summary.writerow(['blur_px', 'noise_sd', 'marker', 'detected', 'total', 'rms_shift_px'])
        for blur in (0, 3):
            base = cv2.GaussianBlur(original, (0, 0), blur) if blur else original
            results = {key: [] for key in COLORS}
            for sigma in levels:
                shifts = {key: [] for key in COLORS}
                count = 20 if sigma else 1
                for seed in range(count):
                    rng = np.random.default_rng(seed)
                    noise = rng.standard_normal(base.shape, dtype=np.float32)
                    rgb = np.clip(np.rint(base + sigma * noise), 0, 255).astype(np.uint8)
                    for key, point in detect(rgb).items():
                        if point is None:
                            rows.writerow([blur, sigma, seed, key, '', '', ''])
                            continue
                        delta = np.linalg.norm(point - reference[key])
                        shifts[key].append(delta)
                        rows.writerow([blur, sigma, seed, key, *point, delta])
                for key, values in shifts.items():
                    rms = np.sqrt(np.mean(np.square(values))) if values else np.nan
                    summary.writerow([blur, sigma, key, len(values), count, rms])
                    results[key].append(rms)
            for axis, key, label in zip(axes, COLORS, labels):
                axis.plot(levels, results[key], marker='o', label=f'Rozmycie σ = {blur} px')
                axis.set_title(label)
                axis.set_xticks(levels)
                axis.grid(alpha=0.25)
        axes[0].set_ylabel('Przesunięcie środka, RMS [px]')
        axes[0].legend(fontsize=8)
        fig.supxlabel('Odchylenie standardowe dodanego szumu [poziomy RGB]', fontsize=10)
        fig.tight_layout()
        fig.savefig(HERE / 'wykres.png', dpi=180)


if __name__ == '__main__':
    run()
