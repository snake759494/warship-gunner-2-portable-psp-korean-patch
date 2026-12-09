import struct,sys,os
sys.path.insert(0,os.path.dirname(__file__)); import mdis
D=mdis.D; OFF=mdis.OFF
def xref(target):
    res=[]
    code_end=0x1d5900
    lui={}
    for p in range(OFF,OFF+code_end,4):
        w=struct.unpack_from('<I',D,p)[0]; op=w>>26
        if op==0x0f: lui[(w>>16)&31]=( (w&0xffff)<<16, p)
        elif op in (0x09,0x23,0x2b,0x21,0x25,0x20,0x24,0x28,0x29,0x0d):
            rs=(w>>21)&31
            if rs in lui:
                hi,lp=lui[rs]
                if p-lp<0x40:
                    v=(hi+((w&0xffff)^0x8000)-0x8000)&0xffffffff
                    if v==target: res.append(p-OFF)
    return res
if __name__=='__main__':
    for a in sys.argv[1:]:
        t=int(a,16); print(a,[hex(x) for x in xref(t)])
