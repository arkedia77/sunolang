import sys,re,collections
sys.path.insert(0,'/Users/purple/sunolanguage/scripts')
from json_to_db import get_conn
c=get_conn(); cur=c.cursor()
cur.execute("select creator, lyrics from songs where lyrics is not null and length(lyrics)>20")
H=re.compile(r'[가-힣]')
songs=collections.Counter(); hit=collections.Counter(); lines_tot=0; mono_tot=0; words=collections.Counter()
for cr,ly in cur.fetchall():
    songs[cr]+=1; got=False
    for ln in ly.splitlines():
        t=re.sub(r'\[.*?\]|\(.*?\)','',ln).strip()
        if not t: continue
        h=H.findall(t)
        if not h: continue
        lines_tot+=1
        core=re.sub(r'[^가-힣A-Za-z0-9]','',t)
        if len(h)==1 and core==h[0]:
            mono_tot+=1; got=True; words[h[0]]+=1
    if got: hit[cr]+=1
print('songs',sum(songs.values()),'with_mono',sum(hit.values()),'lines',lines_tot,'mono_lines',mono_tot)
for cr,n in songs.most_common(10): print(cr,n,hit[cr],f"{hit[cr]/n:.1%}")
print(words.most_common(15))
# 양성통제 + 표본
def is_mono(ln):
    t=re.sub(r'\[.*?\]|\(.*?\)','',ln).strip(); h=H.findall(t)
    return bool(h) and len(h)==1 and re.sub(r'[^가-힣A-Za-z0-9]','',t)==h[0]
print('ctrl', [is_mono(x) for x in ['30분','툭','툭!','[Bridge]','툭 툭','너 (oh)','Oh 너','너를']])
import random; random.seed(1)
cur.execute("select global_id, lyrics from songs where lyrics is not null")
ex=[]
for gid,ly in cur.fetchall():
    L=ly.splitlines()
    for i,ln in enumerate(L):
        if is_mono(ln): ex.append((gid,' / '.join(x.strip() for x in L[max(0,i-1):i+2])))
for e in random.sample(ex,8): print(e)
