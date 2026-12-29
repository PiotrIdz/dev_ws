"""Schematy do rozdziałów 2, 3, 5 i 8. Uruchomienie nie wymaga ROS."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Arc, FancyArrowPatch

ROOT = Path(__file__).resolve().parent
INK, TEAL, ORANGE = '#183347', '#006d6c', '#a34319'
GREY, LIGHT = '#506676', '#cfdae1'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11,
                     'svg.fonttype': 'none', 'svg.hashsalt': 'mgr-rysunki'})


def canvas(height):
    fig = plt.figure(figsize=(11, height/100))
    ax = fig.add_axes((0,0,1,1), xlim=(0,1100), ylim=(0,height))
    ax.set_axis_off()
    return fig, ax


def label(ax,x,y,t,c=INK,size=11,bold=False,align='center',**kw):
    ax.text(x,y,t,ha=align,va='center',color=c,fontsize=size,
            weight='bold' if bold else 'normal',**kw)


def line(ax,points,c=INK,lw=1.4,ls='-'):
    ax.plot(*zip(*points),color=c,linewidth=lw,ls=ls,solid_capstyle='round')


def arrow(ax,points,c=INK,style='-|>',lw=1.4,ls='-'):
    if len(points)>2:
        line(ax,points[:-1],c,lw,ls)
    ax.add_patch(FancyArrowPatch(*points[-2:],arrowstyle=style,mutation_scale=14,
                                lw=lw,ls=ls,color=c,shrinkA=0,shrinkB=0))


def save(fig,name):
    path = ROOT / (name + '.svg')
    fig.savefig(path, metadata={'Date': None})
    path.write_text(''.join(row.rstrip() + '\n' for row in path.read_text().splitlines()))
    plt.close(fig)


def box(ax,x,y,w,title,sub,accent=INK):
    ax.add_patch(Rectangle((x,y),w,76,fc='white',ec=accent,lw=1.3))
    label(ax,x+w/2,y+49,title,accent,11,True)
    label(ax,x+w/2,y+23,sub,INK,10)


def petla():
    fig,ax=canvas(485)
    label(ax,20,459,'Tor sterowania',INK,13,True,'left')
    box(ax,20,340,220,'Kamera w Gazebo','1280 × 720 px, 30 Hz')
    box(ax,310,340,210,'Bufor obrazów','warunek wieku klatki')
    box(ax,590,340,212,'Detektor','środek obszaru RGB')
    box(ax,870,340,210,'Decyzja co 1,8 s','próg 4 px')
    for start,end,t in [(240,310,'RGB'),(520,590,'klatka'),(802,870,'u, v')]:
        arrow(ax,[(start,377),(end,377)])
        label(ax,(start+end)/2,396,t,INK,9.5)
    box(ax,20,175,220,'Model gimbala','azymut i elewacja')
    box(ax,360,175,325,'Kontroler trajektorii','pozycja, aktualizacja 200 Hz')
    box(ax,870,175,210,'Obsługa poleceń','sprawdzenie 10 Hz')
    arrow(ax,[(975,340),(975,251)])
    label(ax,982,295,'zadane kąty',INK,9.5,False,'left')
    arrow(ax,[(870,213),(685,213)])
    label(ax,778,231,'trajektoria 1,5 s',INK,10)
    arrow(ax,[(360,213),(240,213)])
    label(ax,300,231,'pozycje',INK,10)
    arrow(ax,[(80,251),(80,340)])
    label(ax,94,299,'ruch kamery',INK,10,False,'left')
    arrow(ax,[(212,251),(212,287),(920,287),(920,340)],TEAL)
    label(ax,543,305,'Odczyt kątów przegubów z własnym znacznikiem czasu',TEAL,10.5)
    line(ax,[(20,143),(1080,143)],LIGHT)
    label(ax,20,115,'Ocena po zakończeniu próby',TEAL,12,True,'left')
    label(ax,1080,115,'Dane odniesienia nie sterują ruchem',GREY,10,False,'right')
    for y,t,r in [(77,'Wszystkie odebrane klatki','chwila wejścia w pasmo 4 px'),
                  (40,'Pozycja i kierunek kamery z Gazebo oraz środek kuli','kąt między osią kamery a kierunkiem do kuli')]:
        label(ax,20,y,t,INK,10.5,False,'left')
        arrow(ax,[(570,y),(645,y)],TEAL)
        label(ax,665,y,r,TEAL,10.5,False,'left')
    save(fig,'petla')


def geometria():
    fig,ax=canvas(470)
    label(ax,25,446,'a) Widok z góry',INK,13,True,'left')
    label(ax,567,446,'b) Widok z prawej strony',INK,13,True,'left')
    line(ax,[(540,25),(540,457)],LIGHT)
    # Oba widoki w położeniu zerowym, wielkości przesunięć w metrach.
    for x,y,xlab,ylab in [(125,338,'x','y'), (672,74,'x','z')]:
        arrow(ax,[(x,y),(x+125,y)],GREY)
        arrow(ax,[(x,y),(x,y+65)],GREY)
        label(ax,x+138,y,xlab,GREY)
        label(ax,x-16,y+78,ylab,GREY)
        ax.plot(x,y,'o',color=INK,ms=5)
        label(ax,x-16,y-16,'O',INK,11,True)
    # Widok z góry
    line(ax,[(125,338),(125,138),(195,138)],INK,2.4)
    line(ax,[(125,338),(50,338)],GREY,.8)
    line(ax,[(125,138),(50,138)],GREY,.8)
    arrow(ax,[(62,338),(62,138)],GREY,'<->',1.0)
    label(ax,40,238,'0,40 m',GREY,10.5,rotation=90)
    for x in (125,195):
        line(ax,[(x,138),(x,75)],GREY,.8)
    arrow(ax,[(125,88),(195,88)],GREY,'<->',1.0)
    label(ax,160,63,'0,14 m',GREY,10.5)
    ax.add_patch(Arc((125,338),91,91,theta1=0,theta2=65,color=ORANGE,lw=1.6))
    arrow(ax,[(148,377),(140,382)],ORANGE)
    label(ax,178,385,'ψ',ORANGE,13,True)
    label(ax,279,364,'Oś azymutu',INK,11,True,'left')
    arrow(ax,[(269,364),(224,364),(201,308),(132,335)],INK,lw=.9)
    # Widok boczny
    line(ax,[(672,155),(672,369),(742,349)],INK,2.4)
    line(ax,[(672,74),(672,155)],GREY,.9,':')
    for y in (74,369):
        line(ax,[(672,y),(592,y)],GREY,.8)
    arrow(ax,[(605,74),(605,369)],GREY,'<->',1)
    label(ax,583,220,'0,59 m',GREY,10.5,rotation=90)
    line(ax,[(672,369),(840,369)],GREY,1,':')
    arrow(ax,[(825,401),(825,369)],GREY,lw=1)
    arrow(ax,[(825,317),(825,349)],GREY,lw=1)
    label(ax,879,386,'0,04 m',GREY,10.5)
    label(ax,786,215,'Oś elewacji',INK,11,True,'left')
    arrow(ax,[(778,215),(744,215),(674,363)],INK,lw=.9)
    for bx,by,cx,cy in [(125,138,195,138),(672,369,742,349)]:
        ax.plot(bx,by,'o',mfc='white',mec=INK,ms=9,mew=1.5)
        label(ax,bx-16,by+16,'B',INK,11,True)
        arrow(ax,[(cx,cy),(cx+282,cy)],TEAL,lw=2)
        ax.plot(cx,cy,'o',color=TEAL,ms=7)
        label(ax,cx+3,cy+36,'C',TEAL,11,True)
        label(ax,cx+180,cy-21,'oś optyczna',TEAL,10.5,True)
    label(ax,280,46,'B i C przy zerowych kątach',GREY,10,False,'left')
    label(ax,903,240,'Dodatnia elewacja',ORANGE,10.5,True)
    arrow(ax,[(778,101),(953,101)],GREY,lw=1)
    arrow(ax,[(778,101),(939,196)],ORANGE,lw=1.7)
    ax.add_patch(Arc((778,101),85,85,theta1=0,theta2=30,color=ORANGE,lw=1.3))
    label(ax,837,117,'θ',ORANGE,11,True)
    label(ax,903,44,'Kierunek patrzenia w górę',GREY,10)
    save(fig,'geometria')


def czas():
    fig,ax=canvas(482)
    folder=ROOT.parent/'faza'/'seria_01'
    dec=np.genfromtxt(folder/'decyzje_1.csv',dtype=None,encoding='utf8',delimiter=',',names=True)
    kl=np.genfromtxt(folder/'obrazy_1.csv.gz',dtype=None,encoding='utf8',delimiter=',',names=True)
    d=dec[dec['proba']==1]
    f=kl[kl['proba']==1]
    t0=d['ns'][0]
    td,ti,tq=[(d[k][1]-t0)/1e6 for k in ('ns','obraz_ns','stan_ns')]
    ticks=(np.loadtxt(folder/'timer_1.txt',dtype=np.int64)-t0)/1e6
    wait=ticks[ticks>0][0]
    t=(f['ns']-t0)/1e6
    j=np.searchsorted(t,td,side='right')
    rho=np.hypot(f['du'],f['dv'])
    def px(v):
        return f'{v:.2f} px'.replace('.',',')
    label(ax,20,454,'a) Od pierwszej do drugiej decyzji',INK,13,True,'left')
    x=lambda ms: 73+ms/1800*948
    arrow(ax,[(x(0),344),(1068,344)],GREY,lw=1)
    ax.add_patch(Rectangle((x(wait),356),x(1500)-x(0),36,ec=TEAL,fc='#e8f4f3',lw=1.2,ls='--'))
    label(ax,x(wait+750),374,'Planowany czas trajektorii 1500 ms',TEAL,11,True)
    for m,c in [(0,INK),(wait,TEAL),(wait+1500,TEAL),(td,INK)]:
        line(ax,[(x(m),336),(x(m),405)],c,1.1)
    label(ax,x(0),316,'0',INK)
    label(ax,x(wait)+4,316,f'{wait:.0f}',TEAL)
    label(ax,x(wait+1500),316,f'{wait+1500:.0f}',TEAL)
    label(ax,x(td),316,f'{td:.0f} ms',INK)
    label(ax,73,421,'Pierwsza decyzja',INK,10,True,'left')
    label(ax,1021,421,'Druga decyzja',INK,10,True,'right')
    line(ax,[(20,282),(1080,282)],LIGHT,1)
    label(ax,20,257,'b) Obrazy w pobliżu drugiej decyzji',INK,13,True,'left')
    z=lambda ms: 88+(ms-1570)*3.58
    arrow(ax,[(z(1570),130),(1065,130)],GREY,lw=1)
    for tt in t[(t>=1570)&(t<=1845)]:
        ax.plot(z(tt),130,'o',color=GREY,ms=4)
    for v,value,xt,yt,title in [
        (ti,np.hypot(d['du'][1],d['dv'][1]),140,68,'Wybrana klatka'),
        (t[j-1],rho[j-1],705,68,'Przed decyzją'),
        (t[j],rho[j],968,68,'Po decyzji')]:
        col=ORANGE if v==ti else TEAL
        ax.plot(z(v),130,'o',color=col,ms=8)
        line(ax,[(z(v),121),(z(v),104),(xt,91)],col,1)
        label(ax,xt,yt,title,col,10.5,True)
        label(ax,xt,yt-27,f'{v:.0f} ms   ·   '+px(value),INK,10.5)
    line(ax,[(z(td),107),(z(td),217)],INK,1.6)
    line(ax,[(z(ti),141),(z(ti),205)],ORANGE,1)
    arrow(ax,[(z(ti),188),(z(td),188)],ORANGE,'<->',1.25)
    label(ax,(z(ti)+z(td))/2,210,f'Wiek wybranej klatki {td-ti:.0f} ms',ORANGE,11,True)
    label(ax,z(td)+12,207,f'Decyzja {td:.0f} ms',INK,10,True,'left')
    label(ax,445,87,f'Stan przegubów z {tq:.0f} ms',GREY,10.5)
    label(ax,445,60,f'Wiek stanu {td-tq:.0f} ms',GREY,10)
    save(fig,'czas')


def piksele():
    fig,ax=canvas(345)
    label(ax,25,317,'Położenie środka obrazu w poziomie',INK,13,True,'left')
    for j in range(4):
        x=285+130*j
        ax.add_patch(Rectangle((x,117),130,102,fc=('#f2f6f7' if j in (0,3) else '#e2f1ef'),ec=GREY,lw=1))
        ax.plot(x+65,168,'o',color=INK,ms=5)
        label(ax,x+65,245,str(638+j),INK,11,True)
        label(ax,x+65,89,str(638+j)+',5',TEAL,11,True)
    label(ax,25,245,'Indeks kolumny',INK,11,True,'left')
    label(ax,25,89,'Od lewej krawędzi [px]',TEAL,11,True,'left')
    line(ax,[(545,55),(545,283)],ORANGE,1.8)
    arrow(ax,[(845,244),(790,277),(545,277)],ORANGE,lw=1.2)
    label(ax,852,244,'639,5',ORANGE,12,True,'left')
    arrow(ax,[(845,88),(790,55),(545,55)],ORANGE,lw=1.2)
    label(ax,852,88,'640,0 px',ORANGE,12,True,'left')
    label(ax,846,166,'Środek kadru',ORANGE,11,True,'left')
    label(ax,545,26,'Każdy punkt oznacza środek jednego piksela.',GREY,10)
    save(fig,'piksele')


def doswiadczenia():
    fig, ax = canvas(536)
    label(ax, 15, 507, 'Etap', size=13, bold=True, align='left')
    label(ax, 371, 507, 'Co sprawdzam', size=13, bold=True, align='left')
    label(ax, 1085, 507, 'Liczba prób', size=13, bold=True, align='right')
    rows = [
        ('Odpowiedź przegubów', 'Kiedy kończy się ruch przy zadanej rampie?', '12 + 12'),
        ('Pilotaż', 'W których warunkach zmienia się decyzja?', '18'),
        ('Seria główna', 'Czy wynik powraca przy dwóch fazach startu?', '36'),
        ('Weryfikacja', 'Co zmienia rozpoczęcie ruchu z przeciwnej strony?', '12'),
        ('Porównanie A i B', 'Co zmienia wspólna konwencja współrzędnych?', '12'),
    ]
    for i, (name, question, count) in enumerate(rows):
        y = 449 - 77*i
        ax.add_patch(Rectangle((15, y-24), 310, 48, ec=INK, fc='white', lw=1.1))
        label(ax, 170, y, name, size=12, bold=True)
        label(ax, 371, y, question, size=12, align='left')
        label(ax, 1075, y, count, size=13, align='right')
        if i < 4:
            arrow(ax, [(170, y-25), (170, y-52)], lw=1.1)
    line(ax, [(15, 92), (1085, 92)], GREY, 1, '--')
    label(ax, 15, 60, 'Osobna próba jednej osi', size=12, bold=True, align='left')
    label(ax, 371, 60, 'Które zdjęcia były dostępne pod koniec ruchu?', size=12, align='left')
    label(ax, 1075, 60, '5 par¹', size=13, align='right')
    label(ax, 15, 19, '¹ Plan obejmował pięć par. Po powtórzeniach jedna spełniła oba warunki ciągłości.', size=11, align='left')
    save(fig, 'doswiadczenia')


if __name__ == '__main__':
    geometria()
    petla()
    czas()
    piksele()
    doswiadczenia()
