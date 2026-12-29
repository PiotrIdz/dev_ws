"""Roboczy PDF z Praca.md. Python 3, ReportLab, Matplotlib, CairoSVG lub librsvg, Pillow i fonty Liberation Sans."""
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.sax.saxutils import escape
import re
try:
    import cairosvg
except ImportError:
    import cairo
    import gi
    gi.require_version('Rsvg', '2.0')
    from gi.repository import Rsvg
    cairosvg = None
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
ink = '#000000'
for name, suffix in zip(['L','LB','LI','LBI'],['Regular','Bold','Italic','BoldItalic']):
    pdfmetrics.registerFont(TTFont(name, '/usr/share/fonts/truetype/liberation/LiberationSans-'+suffix+'.ttf'))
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
        url = 'https://github.com/PiotrIdz/dev_ws/blob/5c1f014c0b16e3ef82dadc045123b5eccfbe2035/'+str(path)
    return f'<a href="{url}">{text}</a>'


def markup(s):
    def plain(v):
        v = re.sub(r'\[([^\]]+)\]\(((?:[^()]|\([^()]*\))+)\)',link,escape(v))
        v = re.sub(r'\*\*(.*?)\*\*',r'<b>\1</b>',v)
        v = re.sub(r'\*([^*]+)\*',r'<i>\1</i>',v)
        v = re.sub(r'(\d) (ms|px|mrad|rad|µrad|Hz|s|mm|m)\b', r'\1' + '\u00a0' + r'\2', v)
        return re.sub(r'(?<!\S)([aAiIoOuUwWzZ]) ',r'\1'+'\u00a0',v)
    return ''.join(inline(re.match(r'\$(.*)\$',v)) if v.startswith('$') else plain(v)
                   for v in re.split(r'(\$[^$]+\$)',s) if v)


def pg(canvas, doc):
    if doc.page==1:
        return
    canvas.saveState()
    canvas.setFont('L',10)
    x = (30 if doc.page%2 else 20)*mm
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
            # Osobna paleta do druku. Pliki źródłowe schematów pozostają bez zmian.
            svg = path.read_text()
            for color, shade in {'183347':'000000', '006d6c':'222222', '506676':'444444',
                                 'a34319':'555555', 'cfdae1':'bbbbbb', 'e8f4f3':'eeeeee',
                                 'e2f1ef':'dddddd', 'f2f6f7':'f5f5f5'}.items():
                svg = svg.replace('#'+color, '#'+shade)
            if cairosvg:
                cairosvg.svg2png(bytestring=svg.encode(),write_to=str(dest),output_width=2060)
            else:
                handle = Rsvg.Handle.new_from_data(svg.encode())
                _, _, _, _, _, box = handle.get_intrinsic_dimensions()
                size = Rsvg.Rectangle()
                size.width = 2060
                size.height = round(size.width * box.height / box.width)
                surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(size.width), int(size.height))
                handle.render_document(cairo.Context(surface), size)
                surface.write_to_png(str(dest))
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
            cell = re.sub(r'(\d) (ms|px|mrad|rad|s)\b', r'\1' + '\u00a0' + r'\2', cell.strip())
            row.append(Paragraph(markup(cell),style(9,11,'LB' if not j else 'L',
                            ink,alignment=0 if not i else 1)))
        data.append(row)
    n=len(data[0])
    ratios={3:[.48,.26,.26],4:[.24,.24,.26,.26],5:[.21,.16,.19,.19,.25],
            6:[.15,.18,.16,.17,.16,.18],7:[.15,.10,.12,.15,.14,.21,.13]}[n]
    if v.startswith('| Odchylenie [rad] | Faza') and n == 7:
        ratios = [.145,.095,.15,.135,.135,.17,.17]
    if v.startswith('| Kierunek startu | Blok'):
        ratios = [.195,.08,.17,.17,.145,.24]
    for prefix, columns in (
            ('| Wielkość | Wartość', [.32,.23,.45]),
            ('| Seria | Warunki', [.19,.4,.15,.26]),
            ('| Wielkość | Próba', [.5,.25,.25]),
            ('| Przewidywanie', [.4,.25,.35]),
            ('| Promień oceny', [.16,.28,.28,.28])):
        if v.startswith(prefix):
            ratios = columns
    return Table(data,colWidths=[width*r for r in ratios],style=TableStyle([
        ('LINEABOVE',(0,0),(-1,0),.8,colors.black),
        ('LINEBELOW',(0,0),(-1,0),.5,colors.black),
        ('LINEBELOW',(0,-1),(-1,-1),.8,colors.black),
        ('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),4),
        ('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),
        ('BOTTOMPADDING',(0,0),(-1,-1),4)]))


def render(old):
    doc=Document(str(out),pagesize=A4,title=title,author=author,showBoundary=0)
    doc.positions={}
    for name,left,other in [('odd',30,'even'),('even',20,'odd')]:
        frame=Frame(left*mm,25*mm,width,h-50*mm,topPadding=0,bottomPadding=0,leftPadding=0,rightPadding=0)
        doc.addPageTemplates(PageTemplate(id=name,frames=[frame],onPage=pg,autoNextPageTemplate=other))
    def centered(label, size, font='L'):
        return Paragraph(escape(label), style(size, size*1.3, font, alignment=1))
    flow=[Spacer(1,9*mm),centered('POLITECHNIKA WARSZAWSKA',17,'LB'),
          Spacer(1,2*mm),centered('Wydział Mechatroniki',14),
          Spacer(1,37*mm),centered(author,15),Spacer(1,16*mm),
          centered(title.replace('w środowisku','w\u00a0środowisku'),17,'LB'),Spacer(1,15*mm),centered('Praca magisterska',14),
          Spacer(1,3*mm),centered('Wersja robocza do konsultacji',11,'LI'),
          Spacer(1,54*mm),centered('Warszawa 2026',12)]
    cap=style(9,11.5,spaceBefore=5,spaceAfter=5)
    body=style(11,13.8,spaceAfter=4,alignment=4,autoLeading='max')
    chapter=''
    heads,figs,tabs=[],[],[]
    toc=[]
    seq=iter(src[2:])
    def header(label,level=0):
        tag='h'+str(len(heads))
        heads.append((tag,label,level))
        flow.append(entry(Paragraph(label,style(13 if level else 14,17 if level else 19,
            'LB',spaceBefore=9 if level else 0,
            spaceAfter=7 if level else 13,keepWithNext=True)),tag,label,level))
    def listing(items):
        result=[]
        for tag,label,lev in items:
            st=style(9.8 if lev else 10.5,12.1,'L' if lev else 'LB',leftIndent=12*lev)
            pair=[Paragraph(f'<a href="#{tag}">'+escape(label)+'</a>',st),
                  Paragraph(str(old.get(tag,0)),style(10,12.6,'L',alignment=2))]
            result.append(Table([pair],colWidths=[width-25,25],style=TableStyle([
                ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),1.2 if lev else 3),
                ('BOTTOMPADDING',(0,0),(-1,-1),1.2),('LEFTPADDING',(0,0),(-1,-1),0),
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
                table_list_at=len(flow)
                flow.append(Spacer(1,12))
            else:
                flow.append(PageBreak())
            header(chapter)
        elif v.startswith('### '):
            if v == '### Dokumentacja techniczna i metodyka doświadczeń':
                flow.append(PageBreak())
            header(v[4:],1)
        elif v.startswith('!['):
            label=re.match(r'!\[(.*?)\]',v)[1]
            tag='f'+str(len(figs)+1)
            figs.append((tag,f'Rys. {len(figs)+1}. '+label,1))
            caption=next(seq)
            assert caption.startswith(f'Rys. {len(figs)}.')
            pictures = v.splitlines()
            block = [figure(pictures[0])]
            if len(pictures) > 1:
                assert len(pictures) == 3
                halves = [figure(item) for item in pictures[1:]]
                for picture in halves:
                    picture.drawHeight *= (width-6)/(2*picture.drawWidth)
                    picture.drawWidth = (width-6)/2
                block += [Spacer(1, 5), Table([[halves[0], '', halves[1]]],
                          colWidths=[(width-6)/2, 6, (width-6)/2], style=TableStyle([
                              (edge+'PADDING', (0,0), (-1,-1), 0)
                              for edge in ('LEFT','RIGHT','TOP','BOTTOM')] +
                              [('VALIGN', (0,0), (-1,-1), 'MIDDLE')]))]
            flow.append(KeepTogether([Spacer(1,4),*block,entry(Paragraph(markup(caption),cap),tag,label),Spacer(1,3)]))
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
            if 'dostęp' in v:
                url = re.search(r'\]\((https://[^)]+)\)', v)[1]
                extra = '<br/><font size="8.6">'+escape(url)+'</font>'
            flow.append(KeepTogether([Paragraph(markup(v)+extra,style(9.7,11.8,spaceAfter=5))]))
        elif chapter=='Wykaz symboli i skrótów' and ' • ' in v:
            symbol, desc = v.split(' • ', 1)
            row = [Paragraph(markup(c),style(10.5,13,autoLeading='max')) for c in (symbol,desc)]
            flow.append(Table([row],colWidths=[29*mm,width-29*mm],style=TableStyle([
                ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0),
                ('TOPPADDING',(0,0),(-1,-1),2),('BOTTOMPADDING',(0,0),(-1,-1),2)])))
        else:
            # Odsyłacze do zbiorów danych są zebrane w załączniku A.
            if v.startswith('[') and ' · [' in v:
                continue
            flow.append(Paragraph(markup(v),body))
    assert len(tabs)==18 and len(figs)==15
    # Tabele w załącznikach są wczytywane po spisie tabel.
    flow[table_list_at:table_list_at]=listing(tabs)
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
