from pathlib import Path
import re, html, json, sys
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path('/private/tmp/libration-procurement-20261001/exchange')
FONT_ROOT = Path('/System/Library/Fonts/Supplemental')
pdfmetrics.registerFont(TTFont('ArialProcurement', str(FONT_ROOT/'Arial.ttf')))
pdfmetrics.registerFont(TTFont('ArialProcurementBold', str(FONT_ROOT/'Arial Bold.ttf')))
pdfmetrics.registerFontFamily('ArialProcurement',normal='ArialProcurement',bold='ArialProcurementBold',italic='ArialProcurement',boldItalic='ArialProcurementBold')
W,H=A4
MARGIN=34
GUTTER=22
FULL=W-2*MARGIN
COL=(FULL-GUTTER)/2
BODY=ParagraphStyle('body',fontName='ArialProcurement',fontSize=10.5,leading=12.4,textColor=colors.HexColor('#202A32'),spaceAfter=4)
HEADING=ParagraphStyle('heading',parent=BODY,fontName='ArialProcurementBold',fontSize=11.3,leading=13.1,spaceBefore=5,spaceAfter=4,textColor=colors.HexColor('#173D50'))
LIST=ParagraphStyle('list',parent=BODY,leftIndent=12,firstLineIndent=-12,spaceAfter=4)
INTRO=ParagraphStyle('intro',parent=BODY,fontSize=10.5,leading=12.4,spaceAfter=0)

def typography(s):
    return s.translate(str.maketrans({'—':'-','–':'-','‑':'-','‒':'-'}))

def markup(s):
    s=html.escape(typography(s),quote=False)
    s=re.sub(r'`([^`]+)`',r'\1',s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    return s

def source_layout(name):
    source=(ROOT/name).read_text()
    blocks=source.strip().split('\n\n')
    title=blocks.pop(0)[2:]
    intro=Paragraph(markup(blocks.pop(0)),INTRO)
    _,ih=intro.wrap(FULL,H)
    top=H-MARGIN-16
    intro_top=top-48
    body_top=intro_top-ih-14
    available=body_top-42
    parts=[]
    for block in blocks:
        lines=block.splitlines()
        if block.startswith('## '):
            parts.append(('heading',Paragraph(markup(block[3:]),HEADING)))
        elif len(lines)>1 and re.match(r'^\d+\. ',lines[0]):
            parts.extend(('list',Paragraph(markup(line),LIST)) for line in lines)
        else:
            parts.append(('body',Paragraph(markup(block),BODY)))
    heights=[]
    for kind,p in parts:
        _,height=p.wrap(COL,H)
        heights.append(height+p.style.spaceBefore+p.style.spaceAfter)
    candidates=[]
    for i in range(1,len(parts)):
        if parts[i-1][0]=='heading':
            continue
        left=sum(heights[:i]);right=sum(heights[i:])
        candidates.append((max(left,right),abs(left-right),i,left,right))
    best=min(candidates)
    if best[0]>available:
        raise RuntimeError(f'{name}: full r2 does not fit at 10.5 pt: {best[0]:.2f} > {available:.2f}')
    return title,intro,intro_top,body_top,parts,heights,best,available

def make(name,write=False):
    title,intro,intro_top,body_top,parts,heights,best,available=source_layout(name)
    short,sub=typography(title).split(' - ',1)
    out=ROOT/(name[:-3]+'.pdf')
    meta={'source':name,'output':out.name,'page_size':'A4','pages':1,'body_font':'ArialProcurement','body_pt':10.5,'body_leading_pt':12.4,'margins_pt':MARGIN,'gutter_pt':GUTTER,'left_height_pt':best[3],'right_height_pt':best[4],'available_height_pt':available,'source_edition':'r3','condensation':'See PDF-CONDENSATION-MANIFEST.md; ASCII dash typography'}
    if write:
        c=canvas.Canvas(str(out),pagesize=A4,pageCompression=1)
        c.setTitle(typography(title));c.setAuthor('Libration - procurement draft')
        c.setSubject('Draft scope for contact and quotation; awaiting independent review')
        top=H-MARGIN-16
        c.setFillColor(colors.HexColor('#173D50'));c.setFont('ArialProcurementBold',20)
        c.drawString(MARGIN,top,short)
        c.setFont('ArialProcurement',11.3)
        c.drawString(MARGIN,top-17,sub)
        c.setStrokeColor(colors.HexColor('#B5C8D0'));c.setLineWidth(.6)
        c.line(MARGIN,top-28,W-MARGIN,top-28)
        _,ih=intro.wrap(FULL,H);intro.drawOn(c,MARGIN,intro_top-ih)
        for x,start,end in [(MARGIN,0,best[2]),(MARGIN+COL+GUTTER,best[2],len(parts))]:
            y=body_top
            for kind,p in parts[start:end]:
                y-=p.style.spaceBefore
                _,height=p.wrap(COL,H)
                p.drawOn(c,x,y-height)
                y-=height+p.style.spaceAfter
        c.setStrokeColor(colors.HexColor('#B5C8D0'))
        c.line(MARGIN,34,W-MARGIN,34)
        c.setFont('ArialProcurement',8.5);c.setFillColor(colors.HexColor('#52636C'))
        c.drawString(MARGIN,22,'LIBRATION  |  Draft procurement scope  |  r3  |  1 October 2026')
        c.drawRightString(W-MARGIN,22,'1 / 1')
        c.showPage();c.save()
    return meta

names=['PROCUREMENT-ACCESSIBILITY-2026-10-01-r3.md','PROCUREMENT-NATIVE-REVIEW-2026-10-01-r3.md']
metadata=[make(n,'--write' in sys.argv) for n in names]
print(json.dumps(metadata,indent=2))
if '--write' in sys.argv:
    (ROOT/'PDF-LAYOUT-METADATA.json').write_text(json.dumps(metadata,indent=2)+'\n')
