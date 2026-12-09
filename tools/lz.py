"""Warship Gunner 2 Portable LZ (matches EBOOT decoder at 0x15d074).
00      end
01-1F   literal run n
20-3F   literal run ((b&1f)<<8)|next
40-7F   RLE (bit 0x20 ignored): b&10 ? count=((b&f)<<8|next)+4 : count=(b&f)+4, then value byte
80-FF   copy (b>>5) bytes from dst-(((b&1f)<<8)|next); then any number of
        60-7F continuation tokens copy (b&1f) more bytes from the same source
optional header: fc aa 55 a7 + 8 bytes
"""
def dec(d,pos=0):
    o=bytearray(); i=pos
    if d[i:i+4]==b'\xfc\xaa\x55\xa7': i+=12
    while True:
        b=d[i]; i+=1
        if b==0: break
        if b<0x20: o+=d[i:i+b]; i+=b
        elif b<0x40:
            n=((b&0x1f)<<8)|d[i]; i+=1; o+=d[i:i+n]; i+=n
        elif b<0x80:
            if b&0x10: n=(((b&0xf)<<8)|d[i])+4; i+=1
            else: n=(b&0xf)+4
            o+=bytes([d[i]])*n; i+=1
        else:
            n=b>>5; dist=((b&0x1f)<<8)|d[i]; i+=1
            s=len(o)-dist
            for k in range(n): o.append(o[s+k])
            s+=n
            while (d[i]&0xe0)==0x60:
                m=d[i]&0x1f; i+=1
                for k in range(m): o.append(o[s+k])
                s+=m
    return bytes(o),i

def comp(data):
    d=bytes(data); n=len(d); out=bytearray(); lit=bytearray()
    heads={}; i=0
    def flush():
        nonlocal lit,out
        p=0
        while p<len(lit):
            k=min(len(lit)-p,8191)
            if k<32: out.append(k)
            else: out+=bytes([0x20|(k>>8),k&0xff])
            out+=lit[p:p+k]; p+=k
        lit=bytearray()
    def ins(j):
        if j+3<=n: heads.setdefault(d[j:j+3],[]).append(j)
    MAXL=7+31*40
    while i<n:
        r=1
        while i+r<n and d[i+r]==d[i] and r<4099: r+=1
        bestL=0;bestD=0
        for j in reversed(heads.get(d[i:i+3],[])[-96:]):
            dist=i-j
            if dist>8191: break
            L=0
            while i+L<n and L<MAXL and d[j+L]==d[i+L]: L+=1
            if L>bestL: bestL,bestD=L,dist
        if r>=4 and r>=bestL:
            flush()
            if r<=19: out+=bytes([0x40|(r-4),d[i]])
            else: out+=bytes([0x50|((r-4)>>8),(r-4)&0xff,d[i]])
            for k in range(r): ins(i+k)
            i+=r; continue
        if bestL>=4:
            flush()
            L=min(bestL,7); out+=bytes([(L<<5)|(bestD>>8),bestD&0xff])
            rem=bestL-L
            while rem>0:
                k=min(rem,31); out.append(0x60|k); rem-=k
            for k in range(bestL): ins(i+k)
            i+=bestL; continue
        lit.append(d[i]); ins(i); i+=1
    flush(); out.append(0)
    return bytes(out)
