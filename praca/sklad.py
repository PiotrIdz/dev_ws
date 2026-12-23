"""Roboczy PDF z Praca.md. Python 3, ReportLab, Matplotlib, CairoSVG, Pillow i fonty Lato."""
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape
import re
import cairosvg
from PIL import Image as Bitmap
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
import matplotlib
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph,
    Table, TableStyle, KeepTogether, PageBreak, Spacer, Image)

base = Path(__file__).resolve().parent
out = base.parent / 'output/pdf/Praca_robocza.pdf'
out.parent.mkdir(parents=True, exist_ok=True)
src = (base/'Praca.md').read_text().strip().split('\n\n')
title, author = src[0][2:], src[1]
w, h = A4
width = 160*mm
ink, accent, gray = '#162835', '#10586A', '#4D6471'
for name, suffix in zip(['L','LB','LI','LBI'],['Regular','Bold','Italic','BoldItalic']):
    pdfmetrics.registerFont(TTFont(name, '/usr/share/fonts/truetype/lato/Lato-'+suffix+'.ttf'))
pdfmetrics.registerFontFamily('L',normal='L',bold='LB',italic='LI',boldItalic='LBI')
matplotlib.rcParams['mathtext.fontset'] = 'stix'
temp = TemporaryDirectory()
tmp = Path(temp.name)


def style(size=11, lead=14, font='L', color=ink, **kw):
    return ParagraphStyle('s',fontName=font,fontSize=size,leading=lead,textColor=colors.HexColor(color),
                          allowWidows=0,allowOrphans=0,**kw)


@lru_cache(None)
def formula(expr, size):
    expr = expr.replace(r'\big','').replace(r'\lVert',r'\Vert').replace(r'\rVert',r'\Vert')
    expr = expr.replace(r'\mathcal B',r'\mathcal{B}').replace(r'\mathrm dt',r'\mathrm{d}t')
    file = tmp/f'm{formula.cache_info().misses}.png'
    depth = math_to_image('$'+expr+'$',str(file),prop=FontProperties(size=size),
                          dpi=360,format='png',color=ink)
    with Bitmap.open(file) as im:
        a,b = im.size
    return str(file),a/5,b/5,depth


def inline(m):
    if re.fullmatch('[a-zA-Z]',m[1]):
        return '<i>'+m[1]+'</i>'
    name,x,y,d = formula(m[1],11.5)
    return f'<img src="{name}" width="{x}" height="{y}" valign="{-d}"/>'


def link(m):
    text,url = m.groups()
    if not url.startswith('https://'):
        path = (base/url).resolve().relative_to(base.parent)
        url = 'https://github.com/PiotrIdz/dev_ws/blob/19431b1b73afa7f795916062ec45b65de7f11e48/'+str(path)
    return f'<a color="{accent}" href="{url}">{text}</a>'


def markup(s):
    def plain(v):
        v = re.sub(r'\[([^\]]+)\]\(((?:[^()]|\([^()]*\))+)\)',link,escape(v))
        v = re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',v)
        v = re.sub(r'\*([^*]+)\*',r'<i>\1</i>',v)
        return re.sub(r'(?<!\S)([aAiIoOuUwWzZ]) ',r'\1'+'\u00a0',v)
    return ''.join(inline(re.match(r'\$(.*)\$',v)) if v.startswith('$') else plain(v)
                   for v in re.split(r'(\$[^$]+\$)',s) if v)


def pg(canvas, doc):
    if doc.page==1:
        return
    canvas.saveState()
    canvas.setFillColor(colors.HexColor(gray))
    canvas.setFont('L',9)
    x = (30 if doc.page%2 else 20)*mm
    canvas.drawString(x,h-16*mm,'Piotr Idźkowski')
    canvas.drawRightString(x+width,h-16*mm,'Wersja robocza do konsultacji')
    canvas.setStrokeColor(colors.HexColor('#BCD0D5'))
    canvas.line(x,h-18.5*mm,x+width,h-18.5*mm)
    (canvas.drawRightString if doc.page%2 else canvas.drawString)(
        x+width if doc.page%2 else x,14*mm,str(doc.page))
    canvas.restoreState()


class Document(BaseDocTemplate):
    def afterFlowable(self, f):
        if hasattr(f,'entry'):
            tag,label,level = f.entry
            self.positions[tag] = self.page
            self.canv.bookmarkPage(tag)
            if tag.startswith('h'):
                self.canv.addOutlineEntry(label, tag, level=level)


def entry(p, tag, label, level=0):
    p.entry = (tag,label,level)
    return p


def figure(v):
    path = base/re.search(r'\]\(([^)]+)\)',v)[1]
    if path.suffix=='.svg':
        dest = tmp/(path.stem+'.png')
        if not dest.exists():
            cairosvg.svg2png(url=str(path),write_to=str(dest),output_width=2060)
        path=dest
    with Bitmap.open(path) as im:
        x,y = im.size
    scale=min(width/x,335/y)
    if path.name=='czas.png':
        scale *= 0.94
    return Image(str(path),width=x*scale,height=y*scale)


def data_table(v):
    data=[]
    for j,line in enumerate(v.splitlines()):
        if j==1:
            continue
        row=[]
        for i,cell in enumerate(line.strip('|').split('|')):
            row.append(Paragraph(markup(cell.strip()),style(8.7,10.6,'LB' if not j else 'L',
                            '#FFFFFF' if not j else ink,alignment=0 if not i else 1)))
        data.append(row)
    n=len(data[0])
    ratios={3:[.48,.26,.26],4:[.24,.24,.26,.26],5:[.21,.16,.19,.19,.25],
            6:[.15,.18,.16,.17,.16,.18],7:[.15,.10,.12,.15,.14,.21,.13]}[n]
    return Table(data,colWidths=[width*r for r in ratios],style=TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor('#254859')),
        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#EAF1F3'),colors.white]),
        ('LINEBELOW',(0,-1),(-1,-1),.6,colors.HexColor(gray)),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),4),
        ('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),
        ('BOTTOMPADDING',(0,0),(-1,-1),4)]))


def render(old):
    doc=Document(str(out),pagesize=A4,title=title,author=author,showBoundary=0)
    doc.positions={}
    for name,left,other in [('odd',30,'even'),('even',20,'odd')]:
        frame=Frame(left*mm,25*mm,width,h-50*mm,topPadding=0,bottomPadding=0,leftPadding=0,rightPadding=0)
        doc.addPageTemplates(PageTemplate(id=name,frames=[frame],onPage=pg,autoNextPageTemplate=other))
    flow=[Spacer(1,18*mm),Paragraph('POLITECHNIKA WARSZAWSKA',style(15,20,'LB',accent)),
          Paragraph('Wydział Mechatroniki',style(14,20)),Spacer(1,40*mm),
          Paragraph('PRACA MAGISTERSKA',style(11,14,'LB',accent)),Spacer(1,6*mm),
          Paragraph(title,style(23,29,'LB')),Spacer(1,14*mm),Paragraph(author,style(16,21)),
          Spacer(1,43*mm),Paragraph('Wersja robocza do konsultacji',style(11,16,'LB',gray)),
          Paragraph('Warszawa 2026',style(11,15))]
    cap=style(9,11.5,color=gray,spaceBefore=5,spaceAfter=5)
    body=style(11,13.8,spaceAfter=5,alignment=4,autoLeading='max')
    chapter=''
    heads,figs,tabs=[],[],[]
    toc=[]
    seq=iter(src[2:])
    def header(label,level=0):
        tag='h'+str(len(heads))
        heads.append((tag,label,level))
        flow.append(entry(Paragraph(label,style(13 if level else 14,17 if level else 19,
            'LB',accent if level else ink,spaceBefore=9 if level else 0,
            spaceAfter=7 if level else 13,keepWithNext=True)),tag,label,level))
    def listing(items):
        result=[]
        for tag,label,lev in items:
            st=style(10 if lev else 10.5,12.6,'L' if lev else 'LB',leftIndent=12*lev)
            pair=[Paragraph(f'<a href="#{tag}">'+escape(label)+'</a>',st),
                  Paragraph(str(old.get(tag,0)),style(10,12.6,'LB',accent,alignment=2))]
            result.append(Table([pair],colWidths=[width-25,25],style=TableStyle([
                ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),1.6 if lev else 4),
                ('BOTTOMPADDING',(0,0),(-1,-1),1.6),('LEFTPADDING',(0,0),(-1,-1),0),
                ('RIGHTPADDING',(0,0),(-1,-1),0)])))
        return result
    for v in seq:
        if v.startswith('## '):
            chapter=v[3:]
            if chapter.startswith('1. '):
                flow.extend([PageBreak(),Paragraph('Spis treści',style(14,18,'LB',spaceAfter=10))])
                toc=len(flow)
            if chapter=='Spis załączników':
                flow.append(PageBreak())
                header('Spis rysunków')
                flow.extend(listing(figs))
                flow.append(Spacer(1,12))
                header('Spis tabel')
                flow.extend(listing(tabs))
                flow.append(Spacer(1,12))
            else:
                flow.append(PageBreak())
            header(chapter)
        elif v.startswith('### '):
            header(v[4:],1)
        elif v.startswith('!['):
            label=re.match(r'!\[(.*?)\]',v)[1]
            tag='f'+str(len(figs)+1)
            figs.append((tag,f'Rys. {len(figs)+1}. '+label,1))
            caption=next(seq)
            assert caption.startswith(f'Rys. {len(figs)}.')
            flow.append(KeepTogether([Spacer(1,4),figure(v),entry(Paragraph(markup(caption),cap),tag,label),Spacer(1,3)]))
        elif v.startswith('Tabela '):
            label=v.split(' Źródło')[0]
            tag='t'+str(len(tabs)+1)
            tabs.append((tag,label,1))
            assert v.startswith(f'Tabela {len(tabs)}.')
            flow.append(KeepTogether([entry(Paragraph(markup(label),cap),tag,label),data_table(next(seq)),
                                      Paragraph('Źródło własne.',cap)]))
        elif v.startswith('$$'):
            fn,x,y,_=formula(' '.join(v[2:-2].split()),13)
            assert x<width
            flow.append(KeepTogether([Spacer(1,3),Image(fn,x,y),Spacer(1,9)]))
        elif chapter in ('Streszczenie','Abstract'):
            flow.append(Paragraph(markup(v),style(12,14.4,spaceAfter=12,alignment=0 if v.startswith('**') else 4)))
        elif chapter=='Bibliografia':
            doi=re.search(r'https://doi.org/((?:[^()]|\([^()]*\))+)\)',v)
            extra=' DOI '+doi[1] if doi else ''
            flow.append(KeepTogether([Paragraph(markup(v)+extra,style(10,12.8,spaceAfter=7))]))
        elif v.startswith('[') and 'https:' not in v:
            flow.append(Paragraph(markup(v),cap))
        else:
            flow.append(Paragraph(markup(v),body))
    assert len(tabs)==13 and len(figs)==15
    flow[toc:toc]=listing(heads)
    doc.build(flow)
    return doc.positions


if __name__=='__main__':
    positions=render({})
    for attempt in range(3):
        current=render(positions)
        if current==positions:
            break
        positions=current
    else:
        raise ValueError('Niestabilna paginacja')
    print(out,current)
