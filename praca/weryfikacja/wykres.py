"""Rysunek na podstawie zapisanych pomiarów, bez uruchamiania ROS."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def wykres(path):
    geo, pairs = [np.genfromtxt(path / f'{k}.csv', names=True, delimiter=',',
                                dtype=None, encoding='utf8') for k in ('geometria', 'pary')]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4.5), layout='constrained')
    navy, blue, red = '#172d44', '#006f75', '#b24e19'
    for ax, title in zip((left, right), ('Różnica położenia środka', 'Czas centrowania')):
        ax.set_title(title, fontsize=13, color=navy, pad=13)
        ax.spines[['top', 'right']].set_visible(False)
        ax.grid(axis='y', color='#dbe3e8', linewidth=.7)
        ax.set_axisbelow(True)
    for i, (age, name) in enumerate([('start','Początek'), ('koniec','Koniec')]):
        g = geo[geo['okno']==age]
        for j, field in enumerate(('elipsa_px','po_px')):
            z = g[field]
            pos = 2*i+j
            left.scatter(pos+np.linspace(-.19,.19,len(z)), z, color=(red,blue)[j], s=21)
            left.plot([pos-.25,pos+.25], [np.median(z)]*2, color=navy, lw=1.5)
            left.text(pos, max(z)+.036, f'{np.median(z):.3f}'.replace('.',','),
                      color=navy, ha='center', fontsize=10)
    left.set(ylim=(0,.96), ylabel='Odległość od środka elipsy [px]')
    left.set_xticks(range(4), ['Początek\nprzed','Początek\npo','Koniec\nprzed','Koniec\npo'])
    for j,(a,name,color) in enumerate([(.2,'Dotychczasowy',blue),(-.2,'Przeciwny',red)]):
        p = pairs[pairs['rad']==a]
        x = np.arange(3)+j*3.7
        right.vlines(x, p['nowy_s'], p['starszy_s'], color=color, lw=1.5)
        for k, (field,label) in enumerate([('nowy_s','Najnowszy obraz'),('starszy_s','Minimum 200 ms')]):
            right.scatter(x,p[field],s=43, facecolor=color if k else 'white', edgecolor=color,
                          label=label if j==0 else None, zorder=3)
        right.text(x[1], .23, name, ha='center', color=color, fontsize=10)
    right.set(ylim=(0,max(pairs['starszy_s'])+1.35), ylabel='Czas [s]', xlabel='Numer bloku w obrębie kierunku startu')
    right.set_xticks([0,1,2,3.7,4.7,5.7], ['1','2','3']*2)
    right.legend(loc='upper center', ncol=2, fontsize=9, frameon=False, handletextpad=.3)
    for ax in (left,right):
        ax.yaxis.set_major_formatter(lambda y, pos: f'{y:g}'.replace('.',','))
    fig.savefig(path / 'weryfikacja.png', dpi=165)
    plt.close(fig)


if __name__ == '__main__':
    wykres(Path(sys.argv[1]))
