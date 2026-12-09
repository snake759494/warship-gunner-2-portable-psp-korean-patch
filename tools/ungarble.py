"""ungarble.py 한글문자열 -> 원래 SJIS 문자열 (패치 폰트에서 깨져 보이는 미번역 텍스트 역추적)"""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
src=open(os.path.join(os.path.dirname(__file__),'build.py'),encoding='utf-8').read()
exec(src.split("I = isobuild.Iso")[0])
for s in sys.argv[1:]:
    b=b''.join(rev[c].to_bytes(2,'big') if c in rev else c.encode('cp932') for c in s)
    print(s,'->',b.decode('cp932'),b.hex())
