import csv, re, sys
from collections import Counter, OrderedDict
from lxml import etree
SRC=sys.argv[1]   # the XHTML of Implementing Regulation (EU) 2026/1740 from the Publications Office
OUT=sys.argv[2].rstrip('/')+'/'   # output folder
X='{http://www.w3.org/1999/xhtml}'
t=etree.parse(SRC)
def txt(e): return ''.join(e.itertext())
def clean(s): return s.strip()   # only trim surrounding whitespace; NBSP kept inside
tabs=[]
for tb in t.iter(X+'table'):
    trs=tb.findall(X+'tbody/'+X+'tr')+tb.findall(X+'tr')
    if trs and len(trs[0])==1 and clean(txt(trs[0])) in('Egypt','Other Countries and Territories'):
        tabs.append((clean(txt(trs[0])),tb,trs))
print('tables found:',[(n,len(r)) for n,_,r in tabs])
def num(s):
    s=s.strip()
    if s in('','-','–','N/A','see below'): return ''
    if re.fullmatch(r'\d+(,\d+)?',s): return s.replace(',','.')
    raise ValueError('unparsed numeric '+repr(s))
odd=[]
cols=['row_no','sector','code_raw','code_digits','description','direct_raw','indirect_raw','total_raw','route_raw','direct','indirect','total']
res={}
for name,tb,trs in tabs:
    assert len(tb.findall('.//'+X+'table'))==0, 'nested'
    fn={'Egypt':'oj-defaults-egypt.csv','Other Countries and Territories':'oj-defaults-other.csv'}[name]
    sector=None; rows=[]; n=0
    for i,tr in enumerate(trs[1:],1):
        cells=tr.findall(X+'td')+tr.findall(X+'th')
        for c in cells:
            if c.get('colspan') not in(None,'1') or c.get('rowspan') not in(None,'1'): odd.append((name,i,'span',c.get('colspan'),c.get('rowspan')))
        vals=[clean(txt(c)) for c in cells]
        if len(cells)!=6:
            odd.append((name,i,'cells=%d'%len(cells),vals)); continue
        if i==1 and vals[0].startswith('Product CN'): continue
        if not re.search(r'\d',vals[0]) and not any(vals[1:]):
            sector=vals[0]; continue
        if not re.fullmatch(r'[\d\s ]+',vals[0]):
            odd.append((name,i,'nonnumeric code',vals))
        n+=1
        d=[num(vals[2]),num(vals[3]),num(vals[4])]
        rows.append([n,sector,vals[0],re.sub(r'\D','',vals[0]),vals[1],vals[2],vals[3],vals[4],vals[5]]+d)
    with open(OUT+fn,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(cols); w.writerows(rows)
    res[name]=rows
    codes=Counter(r[3] for r in rows)
    dup=[c for c,k in codes.items() if k>1]
    if dup: odd.append((name,'repeated codes',dup[:10],len(dup)))
    print(name,'rows',len(rows),'trs',len(trs))
    print(' per sector',dict(Counter(r[1] for r in rows)))
    print(' non-blank total',sum(1 for r in rows if r[11]!=''))
    print(' first',rows[0]); print(' last',rows[-1])
print('oddities',odd)
