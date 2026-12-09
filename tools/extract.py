"""Extract translatable strings.
translation/msg_ja.json     : unique strings from DAT message containers (free length, rebuilt)
translation/inplace_ja.json : unique strings inside other binaries (replaced in place, max byte length)
"""
import glob, os, sys, re, json
sys.path.insert(0, os.path.dirname(__file__))
import msg
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
JP = re.compile('[ぁ-んァ-ヶ一-龠々〆ー]')
KANA = re.compile('[ぁ-んァ-ヶー]')
PREFIX = re.compile(r'^(?:[cm]?\$\d{3}|[cm]?#[gumd]\d*|#m|\s|　)')
STR = re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|[\x20-\x7e\x0a])+')
NUL = b'\x00'

def scan(u):
    for m in STR.finditer(u):
        s = m.group(); st = m.start()
        if st > 0 and u[st - 1] not in (0, 0xff): continue
        if m.end() < len(u) and u[m.end()] != 0: continue
        try: t = s.decode('cp932')
        except UnicodeDecodeError: continue
        yield st, s, t

def good(t):
    jp = len(JP.findall(t))
    if jp < 2: return False
    return bool(KANA.search(t)) or PREFIX.match(t) is not None

SHIPREC = ('0028', '0029', '0030', '0039')
INPLACE_DAT = ('0027', '0038', '0040') + SHIPREC

def inplace_hits(kind, name, u):
    if kind == 'DAT' and name in SHIPREC:
        for r in range(0, len(u), 0x800):
            e = u.index(NUL, r + 1); s = u[r + 1:e]
            try: t = s.decode('cp932')
            except UnicodeDecodeError: continue
            if JP.search(t): yield r + 1, s, t
    else:
        for h in scan(u):
            if good(h[2]): yield h

def sources():
    for f in sorted(glob.glob('work/unp/BEV/*')): yield 'BEV', f
    for f in sorted(glob.glob('work/unp/DAT/*')):
        if os.path.basename(f)[:4] in INPLACE_DAT: yield 'DAT', f

if __name__ == '__main__':
    msgs = {}
    for f in sorted(glob.glob('work/unp/DAT/*')):
        u = open(f, 'rb').read()
        if not msg.is_msgfile(u): continue
        for bi, (o, c, b) in enumerate(msg.parse(u)):
            t = msg.split_text(b)
            if not t: continue
            for p in t:
                if p: msgs.setdefault(p.decode('cp932'), os.path.basename(f)[:4])
    json.dump([{'id': i, 'f': v, 'ja': k} for i, (k, v) in enumerate(msgs.items())],
              open('translation/msg_ja.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    inp = {}
    for kind, f in sources():
        u = open(f, 'rb').read(); name = os.path.basename(f)[:4]
        for st, s, t in inplace_hits(kind, name, u):
            e = inp.setdefault(t, {'max': len(s), 'src': []})
            e['max'] = min(e['max'], len(s))
            if len(e['src']) < 3: e['src'].append('%s/%s@%x' % (kind, name, st))
    json.dump([{'id': i, 'ja': k, 'max': v['max'], 'src': v['src']} for i, (k, v) in enumerate(inp.items())],
              open('translation/inplace_ja.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    print(len(msgs), sum(map(len, msgs)), len(inp), sum(map(len, inp)))
