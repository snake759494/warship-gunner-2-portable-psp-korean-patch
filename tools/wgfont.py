import struct,sys,os
sys.path.insert(0,os.path.dirname(__file__)); import lz
W,H=24,25
def kuten(code):
    hi,lo=code>>8,code&0xff
    row=(hi-0x81 if hi<0xa0 else hi-0xc1)*2
    if lo>=0x9f: row+=1; col=lo-0x9f
    else: col=lo-0x40-(1 if lo>0x7f else 0)
    return row*94+col
def load(u):
    n=struct.unpack_from('<I',u)[0]
    offs=[struct.unpack_from('<I',u,4+4*i)[0] for i in range(n)]
    return [lz.dec(u,o)[0] for o in offs]
def to_img(g):
    from PIL import Image
    im=Image.new('L',(W,H)); px=[]
    for b in g: px+=[(b&15)*17,(b>>4)*17]
    im.putdata(px[:W*H]); return im
