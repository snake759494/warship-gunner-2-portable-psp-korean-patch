import struct,sys,os
sys.path.insert(0,os.path.dirname(__file__)); import lz
def entries(d):
    n,secsz,unit,shift=struct.unpack_from('<4I',d)
    out=[]
    for i in range(n):
        v,=struct.unpack_from('<I',d,16+4*i)
        out.append(((v>>shift)*secsz,(v&((1<<shift)-1))*unit))
    return out
def streams(e):
    """split entry bytes into compressed streams aligned to 0x800"""
    res=[];p=0
    while p<len(e):
        if e[p:p+0x800].strip(b'\0')==b'': p+=0x800; continue
        try: o,end=lz.dec(e,p)
        except Exception: return res,p
        res.append((p,end,o)); p=(end+0x7ff)&~0x7ff
    return res,None

def is_msg(u):
    if len(u)<16: return False
    n,size,base=struct.unpack_from('<3I',u)
    return 0<n<20000 and size==len(u)-4 and base==8*n+12 or (0<n<20000 and size==len(u)-4)
def all_streams(e):
    """try every 0x800 boundary"""
    res=[];p=0
    while p<len(e):
        if e[p:p+0x800].strip(b'\0')==b'': p+=0x800; continue
        try:
            o,end=lz.dec(e,p)
            if end<=len(e) and len(o)>0:
                res.append((p,end,o)); p=(end+0x7ff)&~0x7ff; continue
        except Exception: pass
        p+=0x800
    return res

def rebuild(d, repl):
    """d: archive bytes; repl: {idx: stored bytes}. Replaced entries are appended at the end."""
    n,secsz,unit,shift=struct.unpack_from('<4I',d)
    out=bytearray(d)
    out+=b'\0'*((-len(out))%secsz)
    for idx in sorted(repl):
        data=repl[idx]
        st=len(out)//secsz
        sz=(len(data)+unit-1)//unit
        assert sz < (1<<shift) and st < (1<<(32-shift)), (idx,len(data))
        out+=data; out+=b'\0'*((-len(out))%secsz)
        struct.pack_into('<I',out,16+4*idx,(st<<shift)|sz)
    return bytes(out)

def repack(d, repl):
    """rebuild archive sequentially in index order, every entry padded to secsz (game reads i,i+1 contiguously)"""
    n,secsz,unit,shift=struct.unpack_from('<4I',d)
    E=entries(d)
    order=sorted((i for i in range(1,n) if E[i][0]<len(d)),key=lambda i:E[i][0])
    assert E[0][0]==0
    hdr_end=min(E[i][0] for i in order)
    out=bytearray(d[:hdr_end])
    for i in order:
        o,s=E[i]
        data=repl.get(i, d[o:o+s])
        assert len(out)%secsz==0
        st=len(out)//secsz; sz=(len(data)+unit-1)//unit
        assert sz<(1<<shift) and st<(1<<(32-shift)),(i,len(data))
        struct.pack_into('<I',out,16+4*i,(st<<shift)|sz)
        out+=data; out+=b'\0'*((-len(out))%secsz)
    if len(out)<len(d): out+=d[len(out):]
    return bytes(out)
