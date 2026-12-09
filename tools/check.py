"""Validate a translated batch.
usage: python tools/check.py translation/batches/m01.json   (reads m01_ko.json next to it)
Batch item: {"id", "ja", ["max"]}.  _ko file: {"<id>": "<korean>", ...}
Rules: codes preserved in order, no kana/kanji, encodable, width per line (msg) or byte max (inplace/eboot).
"""
import json, re, sys, os, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
CODE = re.compile(r'#(?:o[xy]-?[0-9]+|[cd][0-9a-f]+|[A-Za-z][0-9]*|=|#)|%[-0-9]*[sd]|~[A-Za-z]|@+|\$[0-9]{3}|\n')
BADCH = re.compile('[\u3040-\u30fa\u30fc-\u30ff\u3400-\u9fff\uf900-\ufaff]')

def codes(s):
    return CODE.findall(s)

def enc_ok(ch):
    if '가' <= ch <= '힣': return True
    try: ch.encode('cp932'); return True
    except UnicodeEncodeError: return False

def width(s):
    s = CODE.sub('', s)
    return sum(1 if ord(c) < 0x80 or '｡' <= c <= 'ﾟ' else 2 for c in s)

def nbytes(s):
    return sum(1 if ord(c) < 0x80 or '｡' <= c <= 'ﾟ' else 2 for c in s)

def lines(s):
    return re.split(r'#n|\n', s)

def check_item(it, ko):
    errs = []
    ja = it['ja']
    if codes(ja) != codes(ko):
        errs.append('codes differ: ja=%s ko=%s' % (codes(ja), codes(ko)))
    b = BADCH.findall(ko)
    if b: errs.append('kana/kanji left: %s' % ''.join(b))
    bad = [c for c in ko if not enc_ok(c)]
    if bad: errs.append('unencodable chars: %r' % ''.join(bad))
    if '~' in CODE.sub('', ko): errs.append('stray ~')
    if 'max' in it:
        if nbytes(ko) > it['max']: errs.append('too long: %d bytes > max %d' % (nbytes(ko), it['max']))
    else:
        lj, lk = lines(ja), lines(ko)
        if len(lj) == len(lk):
            for a, b2 in zip(lj, lk):
                wa, wb = width(a), width(b2)
                if wb > wa and not (wa <= 6 and wb <= wa + 2):
                    errs.append('line too wide %d>%d: %r' % (wb, wa, b2))
    return errs

if __name__ == '__main__':
    path = sys.argv[1]
    items = json.load(open(path, encoding='utf-8'))
    kop = path[:-5] + '_ko.json'
    ko = json.load(open(kop, encoding='utf-8')) if os.path.exists(kop) else {}
    nerr = 0; missing = 0
    for it in items:
        k = ko.get(str(it['id']))
        if k is None: missing += 1; continue
        e = check_item(it, k)
        if e:
            nerr += 1
            print('id %s:' % it['id'], ' | '.join(e))
    print('items %d, translated %d, missing %d, with errors %d' % (len(items), len(items) - missing, missing, nerr))
