"""DAT generic block container: u32 n, u32 size(len-4), u32 base, n*(u32 off, u32 cnt); offsets absolute"""
import struct,re
def parse(u):
    n,size,base=struct.unpack_from('<3I',u)
    T=[struct.unpack_from('<2I',u,12+8*k) for k in range(n)]
    offs=sorted(set(o for o,c in T))+[len(u)]
    blocks=[]
    for o,c in T:
        nxt=min(x for x in offs if x>o)
        blocks.append([o,c,u[o:nxt]])
    return blocks
def is_msgfile(u):
    if len(u)<16: return False
    n,size,base=struct.unpack_from('<3I',u)
    return 0<n<20000 and size==len(u)-4 and base==8*n+12
TXT=re.compile(rb'^(?:[\x81-\x9f\xe0-\xef][\x40-\xfc]|[\x20-\x7e\x0a\xa1-\xdf])+$')
def split_text(b):
    """block -> list of strings if text block else None"""
    s=b.rstrip(b'\0')
    if not s: return None
    parts=s.split(b'\0')
    if all(p==b'' or TXT.match(p) for p in parts) and any(re.search(rb'[\x81-\x9f\xe0-\xef]',p) for p in parts):
        return parts
    return None
def build(blocks,newdata):
    """newdata: list of bytes per block (aligned 4). keeps blocks order; dedups identical original offsets"""
    n=len(blocks); base=8*n+12
    out=bytearray(); offmap={}; T=[]
    for (o,c,b),nb in zip(blocks,newdata):
        if o in offmap: T.append((offmap[o],c)); continue
        pos=base+len(out); offmap[o]=pos
        nb=bytes(nb); nb+=b'\0'*((-len(nb))%4); out+=nb; T.append((pos,c))
    hdr=struct.pack('<3I',n,0,base)+b''.join(struct.pack('<2I',*t) for t in T)
    u=hdr+out
    return u[:4]+struct.pack('<I',len(u)-4)+u[8:]
