"""Ilustracja dwóch prób o tym samym wieku klatki w drugiej decyzji."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from ocena import read, source


def case(path):
    fig, axes = plt.subplots(1,2,figsize=(10.8,4.6),gridspec_kw={'width_ratios':[1.4,1]})
    for b,i,color in [(2,9,'#076b80'),(3,5,'#b84416')]:
        d = read(path/f'decyzje_{b}.csv')
        f = read(source(path,f'obrazy_{b}.csv'))
        f,d = f[f['proba']==i],d[d['proba']==i]
        t = (f['ns']-d['ns'][0])/1e9
        e = np.hypot(f['du'], f['dv'])
        frame = (d['obraz_ns'][1]-d['ns'][0])/1e9
        age = (d['ns'][1]-d['obraz_ns'][1])/1e6
        if age != 314:
            raise ValueError('Przykład dotyczy serii 01')
        value = np.hypot(d['du'][1],d['dv'][1])
        axes[0].plot(t,e,color=color,label=f'Blok {b}, próba {i}',lw=1.8)
        axes[1].scatter(frame,value,color=color,zorder=4)
        axes[1].annotate(f'{value:.3f} px'.replace('.',','),(frame,value),
                         xytext=(24,24 if b==3 else -26),textcoords='offset points',
                         color=color,weight='bold',arrowprops=dict(arrowstyle='-',color=color))
    for ax in axes:
        ax.axhline(4,ls='--',color='#385c4c',lw=1)
        ax.axvline(1.8,color='#555555',ls=':',lw=1)
        ax.grid(alpha=.15)
        ax.spines[['right','top']].set_visible(False)
        ax.set_xlabel('Czas od pierwszej decyzji [s]')
    axes[0].set_ylabel('Błąd na obrazie [px]')
    axes[0].set(xlim=(1.35,5.5),ylim=(0,11),title='Przebieg po pierwszym ruchu')
    axes[0].legend(loc='upper right',frameon=False)
    axes[0].text(1.84,10,'Druga decyzja',color='#555555',fontsize=9)
    axes[1].set(xlim=(1.487,1.498),ylim=(3.55,4.24),title='Klatki wybrane do drugiej decyzji')
    axes[1].set_xticks([1.488,1.490,1.492,1.494,1.496])
    axes[1].text(1.4874,4.016,'Próg 4 px',fontsize=9,color='#385c4c')
    axes[1].ticklabel_format(useOffset=False)
    fig.tight_layout()
    fig.savefig(path/'prog.png',dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    case(Path(__file__).parent/'seria_01')
