"""Build Korean glyphs into CHR.BIN entry 1 (24x25 4bpp, LSB nibble first, 16-level palette).
Original container kept byte-identical; replaced glyphs written over their own slot when they fit,
else appended at the end."""
import sys,os,struct
sys.path.insert(0,os.path.dirname(__file__)); import lz, wgfont as F
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT=os.path.join(ROOT,'NanumSquareNeo-bRg.ttf')
PAL=[0,8,16,24,33,45,61,74,86,99,135,193,226,239,247,255]
QT=[min(range(16),key=lambda k:abs(PAL[k]-v)) for v in range(256)]
_fc={}
def render(ch,size=22,font=FONT):
    key=(font,size)
    if key not in _fc: _fc[key]=ImageFont.truetype(font,size*4)
    f=_fc[key]
    im=Image.new('L',(24*4,25*4),0); dr=ImageDraw.Draw(im)
    l,t,r,b=dr.textbbox((0,0),'가',font=f)   # common box for all hangul -> stable baseline
    x=(24*4-(r-l))/2-l; y=(25*4-(b-t))/2-t
    dr.text((x,y),ch,font=f,fill=255)
    return im.resize((24,25),Image.LANCZOS)
def pack(im):
    q=[QT[v] for v in im.getdata()]
    return bytes(q[i]|(q[i+1]<<4) for i in range(0,600,2))
def build(orig_entry, cmap, size=22, font=FONT):
    """re-use space of kanji glyphs (index>=1410) that are not referenced by non-kanji indices; size unchanged"""
    n=struct.unpack_from('<I',orig_entry)[0]
    out=bytearray(orig_entry)
    offs=list(struct.unpack_from('<%dI'%n,orig_entry,4))
    srt=sorted(set(offs))+[len(orig_entry)]
    end={o:srt[k+1] for k,o in enumerate(srt[:-1])}
    keep={offs[i] for i in range(n) if i<1410}
    newidx={F.kuten(c) for c in cmap}
    free=sorted((o,end[o]) for o in set(offs[i] for i in range(1410,n)) if o not in keep)
    holes=[[a,b] for a,b in free]
    for code,ch in sorted(cmap.items()):
        g=lz.comp(pack(render(ch,size,font)))
        for h in holes:
            if h[1]-h[0]>=len(g):
                out[h[0]:h[0]+len(g)]=g; struct.pack_into('<I',out,4+4*F.kuten(code),h[0]); h[0]+=len(g)
                break
        else:
            raise RuntimeError('font space exhausted at %r'%ch)
    first=struct.unpack_from('<I',out,4+4*min(newidx))[0] if newidx else None
    for i in range(1410,n):
        if i not in newidx and offs[i] not in keep and first is not None: struct.pack_into('<I',out,4+4*i,first)
    return bytes(out)
