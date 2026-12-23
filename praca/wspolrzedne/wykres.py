"""Przebiegi kąta osi w czterech próbach pierwszego bloku."""
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
from porownanie import przebieg, read, source


def wykres(path):
    d = read(path / 'decyzje_1.csv')
    p = read(source(path, 'poza_1.csv'))
    rows = read(path / 'proby.csv')
    limit = 1000*np.arctan(4/1108.7654)
    ink = '#20394c'
    plt.rcParams.update({'text.color':ink, 'axes.labelcolor':ink, 'xtick.color':ink,
                         'ytick.color':ink, 'font.size':10, 'axes.spines.top':False,
                         'axes.spines.right':False, 'axes.edgecolor':'#8ba0ad'})
    fig, axes = plt.subplots(1,2,figsize=(10.5,4.2),sharey=True)
    fig.subplots_adjust(left=.077,right=.985,bottom=.18,top=.76,wspace=.10)
    for ax, age, title in zip(axes,(0,200),('Najnowszy obraz','Minimalny wiek 200 ms')):
        ax.set_title(title, loc='left', weight='bold', color=ink, pad=10, fontsize=11)
        ax.set(xlim=(1.4,5.6),ylim=(0,6.45),xlabel='Czas od pierwszej decyzji [s]')
        ax.set_xticks([1.8,2.4,3.0,3.6,4.2,4.8,5.4])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'{x:.1f}'.replace('.',',')))
        ax.axhspan(0,limit,color='#edf4f5')
        ax.axhline(limit,color='#506873',ls='--',lw=1)
        for t in (1.8,3.6):
            ax.axvline(t,ls=':',lw=1,color='#7b8b94')
        for v, col, style in [('A','#244c7b','-'), ('B','#b94d19','--')]:
            r, = rows[(rows['blok']==1)&(rows['min_ms']==age)&(rows['wersja']==v)]
            t, e = przebieg(p, d['ns'][d['proba']==r['proba']][0])
            ax.plot(t,e,style,color=col,lw=2,label='Wersja '+v)
            x = r['gz_wejscie_s']
            ax.scatter(x,np.interp(x,t,e),color=col,s=42,edgecolors='white',zorder=4)
            ax.annotate(f'{x:.3f} s'.replace('.',','),(x,limit),
                        xytext=(8,10) if v=='A' else (-8,-18),textcoords='offset points',
                        ha='left' if v=='A' else 'right',color=col,weight='bold',
                        bbox=dict(facecolor='white' if v=='A' else '#edf4f5',edgecolor='none',pad=1))
        ax.text(5.52,limit-.17,'3,608 mrad',va='top',ha='right',fontsize=9,color='#506873')
    axes[0].set_ylabel('Błąd ustawienia osi [mrad]')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=2,
               frameon=False, handlelength=3)
    fig.savefig(path/'porownanie.png',dpi=180)
    plt.close(fig)


if __name__ == '__main__':
    wykres(Path(sys.argv[1]))
