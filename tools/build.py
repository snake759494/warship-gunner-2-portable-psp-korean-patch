"""Full Korean patch build -> 'Warship Gunner 2 Portable (Korean).iso'"""
import sys, os, struct, json, glob, re
sys.path.insert(0, os.path.dirname(__file__))
import isobuild, arc, lz, mkfont, msg
from extract import inplace_hits, INPLACE_DAT, scan
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
SRC = 'Warship Gunner 2 Portable (Japan).iso'
DST = sys.argv[1] if len(sys.argv) > 1 else 'Warship Gunner 2 Portable (Korean).iso'
U = 'work/iso/PSP_GAME/USRDIR/'
SKIP = os.environ.get('SKIP', '').split(',')

# ---- translations
tr = {}; trp = {}; eb_tr = {}; r_tr = {}
for f in sorted(glob.glob('translation/batches/*.json')):
    if f.endswith('_ko.json'): continue
    ko = f[:-5] + '_ko.json'
    if not os.path.exists(ko): print('MISSING', ko); continue
    K = json.load(open(ko, encoding='utf-8'))
    for it in json.load(open(f, encoding='utf-8')):
        v = K.get(it['id'])
        if v is None: continue
        if it['id'].startswith('r'): r_tr[int(it['id'][1:], 16)] = (v, it['max']); continue
        if it['id'].startswith('e'): eb_tr[int(it['id'][1:], 16)] = v
        elif it['id'][0] in 'pqs': trp[it['ja']] = v
        else: tr[it['ja']] = v
hangul = sorted({c for s in list(tr.values()) + list(trp.values()) + list(eb_tr.values()) + [x[0] for x in r_tr.values()] for c in s if '가' <= c <= '힣'})
print('strings', len(tr), len(eb_tr), 'hangul', len(hangul))
assert len(hangul) <= 2979
import wgfont
codes = []
c = 0x889f
while len(codes) < len(hangul):
    lo = c & 0xff
    if 0x40 <= lo <= 0xfc and lo != 0x7f: codes.append(c)
    c += 1
    if (c & 0xff) > 0xfc: c = (c & 0xff00) + 0x100 + 0x40
assert wgfont.kuten(codes[-1]) < 4389 if codes else True
cmap = dict(zip(codes, hangul)); rev = {ch: k for k, ch in cmap.items()}
def enc(s):
    return b''.join(rev[ch].to_bytes(2, 'big') if ch in rev else ch.encode('cp932') for ch in s)

I = isobuild.Iso(SRC, DST)
# ---- EBOOT
eb = bytearray(open('work/eboot_plain.bin', 'rb').read())
for va in (() if 'EBP' in SKIP else (0x5324, 0x5380)): struct.pack_into('<I', eb, 0xa0 + va, 0x24080000)
for it in ([] if 'EB' in SKIP else json.load(open('translation/eboot_ja.json', encoding='utf-8'))):
    o = it['off']; v = eb_tr.get(o)
    if v is None: continue
    b = enc(v); assert len(b) <= it['max'], (hex(o), v)
    eb[o:o + it['max']] = b + b'\0' * (it['max'] - len(b))
I.replace('/PSP_GAME/SYSDIR/EBOOT.BIN', bytes(eb))
# ---- MCB bundle invalidation
m = bytearray(open(U + 'MCB0.BLN', 'rb').read())
for i in ([] if 'MCB' in SKIP else range(0, len(m), 12)):
    k, o, sz = struct.unpack_from('<3I', m, i)
    if k == 0 and o == 0 and sz == 0: break
    struct.pack_into('<I', m, i, k | 0x7f000000)
I.replace('/PSP_GAME/USRDIR/MCB0.BLN', bytes(m))
# ---- font
f = open('work/unp/CHR/0001.lz', 'rb').read()
d = open(U + 'CHR.BIN', 'rb').read()
import img
crep = {i: lz.comp(img.build('CHR', i, open('work/unp/CHR/%04d.lz' % i, 'rb').read())) for (k, i) in list(img.TARGETS) + list(img.OPAQUE) + list(img.OPAQUE_CAP) if k == 'CHR'}
if 'FONT' not in SKIP: crep[1] = lz.comp(mkfont.build(f, cmap))
I.replace('/PSP_GAME/USRDIR/CHR.BIN', arc.repack(d, crep))

def inplace(kind, name, u):
    u = bytearray(u); n = 0
    hits = {st: (st, s, t) for st, s, t in inplace_hits(kind, name, bytes(u))}
    for st, s, t in scan(bytes(u)):
        if t in trp: hits.setdefault(st, (st, s, t))
    for st, s, t in sorted(hits.values()):
        v = trp.get(t)
        if v is None: continue
        b = enc(v); assert len(b) <= len(s), (kind, name, t, v)
        pad = b' ' if kind == 'BEV' else b'\0'
        u[st:st + len(s)] = b + pad * (len(s) - len(b)); n += 1
    return bytes(u), n
# ---- DAT
d = open(U + 'DAT.BIN', 'rb').read(); rep = {}
for p in sorted(glob.glob('work/unp/DAT/*.lz')):
    name = os.path.basename(p)[:4]; i = int(name); u = open(p, 'rb').read()
    if name == '0004':
        nu = bytearray(u); n = 0
        for o, (v, mx) in r_tr.items():
            b = enc(v); assert len(b) <= mx, (hex(o), v)
            e = u.index(bytes(1), o); nu[o:e] = bytes(e - o); nu[o:o + len(b)] = b; n += 1
        nu = bytes(nu)
    elif name in INPLACE_DAT:
        if 'DATIN' in SKIP: continue
        nu, n = inplace('DAT', name, u)
        if name in ('0028', '0029', '0030', '0039'):   # design records: 0x02 + name + NUL anywhere
            nu = bytearray(nu)
            for m in re.finditer(rb'\x02((?:[\x81-\x9f\xe0-\xef][\x40-\xfc]|[\x20-\x7e])+)\x00', bytes(nu)):
                try: t = m.group(1).decode('cp932')
                except UnicodeDecodeError: continue
                if t in trp:
                    b = enc(trp[t]); L = len(m.group(1)); assert len(b) <= L, t
                    nu[m.start(1):m.end(1)] = b + bytes(L - len(b)); n += 1
            nu = bytes(nu)
    elif msg.is_msgfile(u):
        if 'MSG' in SKIP or (os.environ.get('MSGF') and name not in os.environ['MSGF'].split(',')): continue
        B = msg.parse(u); nd = []; n = 0
        for o, c, b in B:
            parts = msg.split_text(b)
            if not parts: nd.append(b); continue
            np = []
            for q in parts:
                t = q.decode('cp932') if q else ''
                if t in tr and not os.environ.get('IDENT'): np.append(enc(tr[t])); n += 1
                elif os.environ.get('IDENT'): np.append(q); n += 1
                else: np.append(q)
            pad = max(1, len(b) - len(b.rstrip(b'\0')))   # keep original trailing NUL padding
            nd.append(b'\0'.join(np).rstrip(b'\0') + b'\0' * pad)
        nu = msg.build(B, nd)
    else: continue
    if n: rep[i] = lz.comp(nu)
for x in os.environ.get('RECOMP','').split(','):
    if x: rep[int(x)] = lz.comp(open('work/unp/DAT/%s.lz' % x, 'rb').read())
print('DAT entries', len(rep))
I.replace('/PSP_GAME/USRDIR/DAT.BIN', arc.repack(d, rep))
# ---- BEV
d = open(U + 'BEV.BIN', 'rb').read(); rep = {}
for p in sorted(glob.glob('work/unp/BEV/*.lz')):
    name = os.path.basename(p)[:4]; u = open(p, 'rb').read()
    if 'BEV' in SKIP: continue
    nu, n = inplace('BEV', name, u)
    if n: rep[int(name)] = lz.comp(nu)
print('BEV entries', len(rep))
I.replace('/PSP_GAME/USRDIR/BEV.BIN', arc.repack(d, rep))
# ---- textures with Japanese text
import img
for kind in ('EVT', 'DSN'):
    d = open(U + kind + '.BIN', 'rb').read(); rep = {}
    for (k, i) in list(img.TARGETS) + list(img.OPAQUE) + list(img.OPAQUE_CAP):
        if k == kind: rep[i] = lz.comp(img.build(k, i, open('work/unp/%s/%04d.lz' % (k, i), 'rb').read()))
    I.replace('/PSP_GAME/USRDIR/%s.BIN' % kind, arc.repack(d, rep))
    print(kind, 'textures', len(rep))
# ---- XMB: game title and logo caption
import struct as _st, io as _io
sfo = bytearray(I.read('/PSP_GAME/PARAM.SFO'))
kt, dt, n = _st.unpack_from('<III', sfo, 8)
for k in range(n):
    q = 20 + 16 * k; ko, fmt, ln, mx, do = _st.unpack_from('<HHIII', sfo, q)
    if sfo[kt + ko:sfo.index(b'\0', kt + ko)] == b'TITLE':
        v = '워십거너 2 포터블'.encode('utf-8') + b'\0'; assert len(v) <= mx
        sfo[dt + do:dt + do + mx] = v + b'\0' * (mx - len(v)); _st.pack_into('<I', sfo, q + 4, len(v))
I.replace('/PSP_GAME/PARAM.SFO', bytes(sfo))
pic = img.pic0(I.read('/PSP_GAME/PIC0.PNG')); b = _io.BytesIO(); pic.save(b, 'PNG', optimize=True)
print('PIC0', I.replace('/PSP_GAME/PIC0.PNG', b.getvalue()))
I.close()
print('done', DST)
