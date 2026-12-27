"""Rysunek do pracy z rzeczywistych klatek i detekcji pierwszej pary."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
from klatki import decode
from analiza import read

root = Path(__file__).parent
plt.rcParams.update({'font.family':'Liberation Sans','font.size':10,'axes.linewidth':.8})


def load(folder):
    start = int((folder/'komenda.txt').read_text())
    frames = np.genfromtxt(folder/'obrazy.csv', names=True, delimiter=',', dtype=None)
    return (frames['odbior_ns']-start)/1e9, frames['x'], (frames['zdjecie_ns']-start)/1e9


def plot():
    fig = plt.figure(figsize=(7,3.55))
    grid = fig.add_gridspec(3,2,width_ratios=[2.5,1],wspace=.22,hspace=.32,
                            left=.105,right=.98,top=.9,bottom=.15)
    ax = fig.add_subplot(grid[:,0])
    directory = root/'seria_03'/'1A'
    _, results = read(directory)
    idx = [results[3]['stary'], results[0]['stary'], results[0]['nowy']]
    for name,color,style in [('1A','#181818','o-'),('1B','#707070','s--')]:
        t,x,_ = load(root/'seria_03'/name)
        keep = (t > 1.15)&(t < 1.92)
        ax.plot(t[keep],x[keep],style,color=color,lw=1,ms=3,mfc='white',
                label='1,50 s' if name=='1A' else '0,75 s')
    t,x,_ = load(directory)
    for at,i in zip([1.5,1.6,1.8],idx):
        ax.axvline(at,color='.6',lw=.8,ls=':')
        ax.plot(t[i],x[i],'o',color='black',ms=5)
    ax.set(xlim=(1.185,1.87),ylim=(601,645),xticks=np.arange(1.2,1.86,.1),
           yticks=[605,615,625,635,640],xlabel='Czas odbioru od wysłania polecenia [s]',
           ylabel='Współrzędna pozioma [px]')
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v,_: f'{v:.1f}'.replace('.',',')))
    ax.grid(axis='y',color='.87',lw=.65)
    ax.spines[['top','right']].set_visible(False)
    ax.legend(loc='lower right',title='Czas zadany',frameon=True,framealpha=1,edgecolor='white')
    ax.set_title('Pierwsza para pomiarów',fontsize=11)
    frames = {i:rgb for i,rgb in decode(directory/'rgb.xz') if i in idx}
    for k,i in enumerate(idx):
        right = fig.add_subplot(grid[k,1])
        crop = frames[i][326:394,570:710]
        right.imshow(crop,interpolation='nearest')
        right.axvline(69.5,color='black',ls='--',lw=.85)
        right.set_title((f'{t[i]:.3f} s     {x[i]:.2f} px').replace('.',','),fontsize=9,pad=2)
        right.set_xticks([])
        right.set_yticks([])
        for spine in right.spines.values():
            spine.set_linewidth(.5)
    fig.savefig(root/'klatki.png',dpi=300)
    plt.close(fig)


if __name__ == '__main__':
    plot()
