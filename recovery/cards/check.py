import csv
from collections import Counter
from fractions import Fraction
from cards import ids,seq,good,order,judge,repairs

pair=('cabin+interior','base+chassis')
def detail(f,p):
    rs=seq[f]
    verdict=judge(rs,p)
    if verdict!='conflict':return verdict
    k=next(i for i,r in enumerate(rs) if r[2]=='attach' and r[3]==p[1])
    j=next(i for i,r in enumerate(rs) if good(r) and r[3]==p[0])
    assert k<j
    if any(r[2]=='detach' and r[3]==p[1] for r in rs[k+1:j]):return 'removed'
    return 'retained'
rows=[r for r in csv.DictReader(open('decisions.csv')) if r['clean']=='1']
for method in ['early','risk','transfer','supported','twice','thrice','veto','fixed']:
    selected=[r for r in rows if r['method']==('thrice' if method=='fixed' else method)]
    n=Counter(r['target'] for r in selected)
    c=Counter()
    for r in selected:
        f,g=r['target'],r['donor']
        assert ids[f][0]!=ids[g][0] and ids[f][1]==ids[g][1]
        p=(r['before'],r['after']) if method!='fixed' else (pair if pair in order(seq[g]) else ('',''))
        if not p[0]:continue
        assert p in order(seq[g])
        v=detail(f,p)
        w=Fraction(1,n[f])
        c['issued']+=w
        c[v]+=w
        if v=='repair' and p==pair:c['cabin']+=w
        if v=='repair' and len(repairs(seq[f]))==1:c['unique']+=w
    print(method,*(f'{k}={c[k]}' for k in ['issued','repair','unique','cabin','removed','retained','correct_without']))
print('Same cabin rule across all recordings regardless of available demonstration')
print(Counter(detail(f,pair) for f in seq))
for f in seq:
    if detail(f,pair)=='retained':print(f)
for f in seq:
    if detail(f,pair)!='retained':continue
    print(ids[f],[(ids[g][0],all(r[4]=='correct' for r in t),pair in order(t)) for g,t in seq.items() if ids[f][1]==ids[g][1] and ids[f][0]!=ids[g][0]])
for mode in ('whole','through_base','projected'):
    c=Counter()
    for f in seq:
        demos=[]
        for g,t in seq.items():
            if ids[f][1]!=ids[g][1] or ids[f][0]==ids[g][0] or not order(t):continue
            end=next((i+1 for i,r in enumerate(t) if good(r) and r[3]==pair[1]),len(t))
            if mode=='whole' and any(r[4]!='correct' for r in t):continue
            if mode=='through_base' and any(r[4]!='correct' for r in t[:end]):continue
            demos.append(pair in order(t))
        if demos:
            c['eligible']+=1
            w=Fraction(sum(demos),len(demos))
            c['issued']+=w
            c[detail(f,pair)]+=w
    print(mode,*(f'{k}={c[k]}' for k in ['eligible','issued','repair','removed','retained','correct_without']))
def case(key):
    [rs]=[s for f,s in seq.items() if f.split('_')[3]==key]
    return rs
assert pair in repairs(case('9051-c12a'))
assert pair in order(case('9076-c06a'))
assert all(good(r) for r in case('9033-c06a'))
assert (pair[1],pair[0]) in order(case('9033-c06a'))
assert sum(detail(f,pair)=='retained' for f in seq)==7
