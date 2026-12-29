"""Czas wejścia osi oraz różnice w tych samych dziewięciu parach."""
from pathlib import Path
import csv
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.lines import Line2D
import numpy as np


def plot(path):
    with (path/'pary.csv').open() as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 9:
        raise ValueError('Oczekiwano dziewięciu par')
    fig, (a,b) = plt.subplots(1,2,figsize=(10,4.85),sharey=True,
                              gridspec_kw={'width_ratios':[1.12,1]})
    fig.subplots_adjust(left=.15,right=.98,top=.88,bottom=.22,wspace=.115)
    dark, grey = '#161616', '#6b6b6b'
    ys = [10,9,8,6,5,4,2,1,0]
    for ax in (a,b):
        ax.set_ylim(-.6,10.6)
        ax.spines[:].set_visible(False)
        ax.grid(axis='x',color='.87',lw=.8)
        ax.tick_params(length=0,pad=6)
        for y in (3,7):
            ax.axhline(y,color='.77',lw=.8)
    a.set_yticks(ys, [f"Blok {r['blok']}" for r in rows])
    a.set_title('Czas centrowania z pomiaru osi',fontsize=12,pad=12)
    b.set_title('Różnica w obrębie tej samej pary',fontsize=12,pad=12)
    a.set_xlabel('Czas od pierwszej decyzji [s]',labelpad=7)
    b.set_xlabel('Starsza klatka minus najnowsza [s]',labelpad=7)
    a.set_xlim(0, max(5.2,max(float(r['czas_starsza_ms']) for r in rows)/1000+.25))
    b.axvline(0,color=dark,lw=1)
    deltas = np.array([float(r['roznica_os_ms'])/1000 for r in rows])
    b.set_xlim(min(0,np.nanmin(deltas))-.09, max(1.9,np.nanmax(deltas))+.75)
    for i, (row,y) in enumerate(zip(rows,ys)):
        period = int(row['okres_ms'])/1000
        if i%3==1:
            a.text(-.255,y,f'{period:.1f} s'.replace('.',','),weight='bold',ha='center',
                   va='center',transform=a.get_yaxis_transform(),fontsize=11)
            b.plot([period,period],[y-1.42,y+1.42],color=grey,ls='--',lw=1.3)
        x1,x2 = (float(row[k])/1000 for k in ('czas_ref_ms','czas_starsza_ms'))
        a.plot([x1,x2],[y,y],color=grey,lw=1.3)
        a.plot(x1,y,'o',mfc='white',mec=dark,mew=1.4,ms=6.5)
        a.plot(x2,y,'s',color=dark,ms=5)
        val=deltas[i]
        if np.isfinite(val):
            b.plot([0,val],[y,y],color=dark,lw=1.45)
            b.plot(val,y,'o',color=dark,ms=4.5)
            b.text(val+.07,y,f'{val:.3f}'.replace('.',','),va='center',fontsize=9.5,
                   bbox=dict(fc='white',ec='none',pad=.3))
        else:
            b.text(.1,y,'brak potwierdzenia',va='center')
    b.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:g}'.replace('.',',')))
    fig.legend(handles=[Line2D([],[],marker='o',ls='',mfc='white',mec=dark,mew=1.4,label='Najnowsza klatka'),
                        Line2D([],[],marker='s',ls='',color=dark,label='Minimum 200 ms'),
                        Line2D([],[],color=grey,ls='--',label='Jeden okres decyzji')],
               ncol=3,loc='lower center',frameon=False,bbox_to_anchor=(.5,.008))
    fig.savefig(path/'okresy.png',dpi=220)
    plt.close(fig)


if __name__ == '__main__':
    plot(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'seria_01')
