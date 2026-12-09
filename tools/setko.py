"""set translation by Japanese text across msg batches: setko.py ja=ko ..."""
import json,glob,sys
fix=dict(a.split('=',1) if '=' in a else (a,'') for a in [])
def apply(fix):
    for f in sorted(glob.glob('translation/batches/m*.json')):
        if f.endswith('_ko.json'): continue
        L=json.load(open(f,encoding='utf-8')); kf=f[:-5]+'_ko.json'; K=json.load(open(kf,encoding='utf-8')); ch=0
        for it in L:
            if it['ja'] in fix: K[it['id']]=fix[it['ja']]; ch+=1
        if ch: json.dump(K,open(kf,'w',encoding='utf-8'),ensure_ascii=False,indent=0); print(f,ch)
