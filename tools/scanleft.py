"""list remaining Japanese strings (NUL/0xff delimited, >=2 kana) not covered by translations -> translation/left.json"""
import sys,os,glob,json,re,collections
sys.path.insert(0,os.path.dirname(__file__)); from extract import JP,KANA
done=set()
for f in glob.glob('translation/batches/*.json'):
    if f.endswith('_ko.json'): continue
    K=json.load(open(f[:-5]+'_ko.json',encoding='utf-8'))
    done|={i['ja'] for i in json.load(open(f,encoding='utf-8')) if i['id'] in K}
STR=re.compile(rb'(?:[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]|[\x20-\x7e\x0a])+')
ok=re.compile(r'^[\u3000-\u30ff\u4e00-\u9fff\uff01-\uff9f0-9A-Za-z #%$\n@~.,!?()\-+/:=_\[\]<>*&\'"]+$')
R=collections.OrderedDict()
for a in sys.argv[1:]:
    for f in sorted(glob.glob('work/unp/%s/*'%a)):
        u=open(f,'rb').read()
        for m in STR.finditer(u):
            st,en=m.start(),m.end()
            if st and u[st-1] not in (0,0xff): continue
            if en<len(u) and u[en]!=0: continue
            try:t=m.group().decode('cp932')
            except:continue
            if len(KANA.findall(t))>=2 and t not in done and ok.match(t):
                e=R.setdefault(t,{'max':en-st,'src':[]}); e['max']=min(e['max'],en-st); e['src'].append('%s/%s@%x'%(a,os.path.basename(f)[:4],st))
for a in sys.argv[1:]: print(a,sum(1 for v in R.values() if v['src'][0].startswith(a)))
json.dump([{'ja':k,**v} for k,v in R.items()],open('translation/left.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
