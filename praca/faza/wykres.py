"""Wszystkie powtórzenia z podziałem na fazy początku próby."""
import sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
from ocena import read


def plot(path):
    d = read(path/'proby.csv')
    fig, panels = plt.subplots(2, 2, figsize=(10.2, 6.8), sharex=True, sharey='row')
    colors = ['#006881','#bc4b13']
    for col,a in enumerate((.1,.2)):
        panels[0,col].set_title(f'Odchylenie {a} rad'.replace('.',','), fontsize=13)
        for j, phase in enumerate((15,75)):
            for k, age in enumerate((0,200,300)):
                g = d[(d['rad']==a) & (d['wariant_ms']==age) & (d['faza_ms']==phase)]
                center = k + (j-.5)*.32
                x = center+np.array([-.06,0,.06])
                for row,key in enumerate(('wejscie_s','obrot2_mrad')):
                    ax = panels[row,col]
                    y = g[key]
                    if not row:
                        for xi,yi,alt in zip(x,y,g['wejscie_100ms_s']):
                            if abs(yi-alt) > .001:
                                ax.plot([xi,xi],[yi,alt],':',color='#545454')
                                ax.scatter(xi,alt,s=30,facecolor='white',edgecolor='#545454',zorder=3)
                    ax.scatter(x,y,s=25,color=colors[j],zorder=4)
                    ax.hlines(np.median(y),center-.12,center+.12,color=colors[j],lw=2,zorder=3)
    for ax in panels.flat:
        ax.set_xticks(range(3),['Najnowszy','≥ 200 ms','≥ 300 ms'])
        ax.set_xlim(-.48,2.48)
        ax.set_ylim(bottom=-0.65 if ax in panels[1] else 0)
        ax.grid(axis='y',alpha=.22)
        ax.spines[['right','top']].set_visible(False)
    panels[0,0].set_ylabel('Czas centrowania [s]')
    panels[1,0].set_ylabel('Obrót od zdjęcia do drugiej\ndecyzji [mrad]')
    handles = [Line2D([],[],marker='o',color=c,label=f'Faza {p} ms') for c,p in zip(colors,(15,75))]
    handles.append(Line2D([],[],marker='o',ls=':',mfc='white',color='#545454',
                          label='Po dopuszczeniu luk do 100 ms'))
    fig.legend(handles=handles,ncol=3,loc='lower center',frameon=False)
    fig.tight_layout(rect=(0,.06,1,1))
    fig.savefig(path/'fazy.png',dpi=150)
    plt.close(fig)


def compare(path):
    data = read(path / 'kontrola.csv')
    fig, panels = plt.subplots(1,2,figsize=(10,4.4),sharey=True)
    for ax,key,label in zip(panels, ('wiek_ms','obrot_mrad'),
                            ('Wiek wybranego obrazu [ms]','Obrót osi kamery [mrad]')):
        for b,color,marker in zip((1,2,3),('#006881','#bc4b13','#614489'),('o','s','^')):
            subset = data[data['blok']==b]
            ax.scatter(subset[key],subset['przesuniecie_px'],facecolors='none',
                       edgecolors=color,marker=marker,label=f'Blok {b}',s=45,lw=1.4)
        ax.set_xlabel(label)
        ax.grid(alpha=.22)
        ax.spines[['right','top']].set_visible(False)
    panels[0].set_ylabel('Przesunięcie środka znacznika [px]')
    panels[0].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(path / 'przesuniecie.png',dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    plot(Path(sys.argv[1]))
    compare(Path(sys.argv[1]))
