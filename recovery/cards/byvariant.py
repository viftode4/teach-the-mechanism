"""Fixed cabin-first rule by toy variant, and leave-one-actor-out per-variant rule. Run: python3 byvariant.py"""
from collections import Counter,defaultdict
from fractions import Fraction
from cards import ids,seq,good,order,repairs,judge
pair=('cabin+interior','base+chassis')
def detail(f,p):
    rs=seq[f];v=judge(rs,p)
    if v!='conflict':return v
    k=next(i for i,r in enumerate(rs) if r[2]=='attach' and r[3]==p[1])
    j=next(i for i,r in enumerate(rs) if good(r) and r[3]==p[0])
    return 'removed' if any(r[2]=='detach' and r[3]==p[1] for r in rs[k+1:j]) else 'retained'
byv=defaultdict(list)
for f in seq:byv[ids[f][1]].append(f)
def clean(g):return all(r[4]=='correct' for r in seq[g])
# A: fixed rule, per variant, donors = clean other-actor same-variant recordings with pair order
A=defaultdict(Counter)
for f in seq:
    v=ids[f][1]
    d=[g for g in byv[v] if ids[g][0]!=ids[f][0] and clean(g) and pair in order(seq[g])]
    if not d:A[v]['no_donor']+=1;continue
    A[v]['issued']+=1;A[v][detail(f,pair)]+=1
# B: leave-one-actor-out rule: issue cabin-first for target f only if another actor in same variant had pair as a repair
B=defaultdict(Counter)
for f in seq:
    v=ids[f][1];a=ids[f][0]
    if not any(pair in repairs(seq[g]) for g in byv[v] if ids[g][0]!=a):B[v]['silent']+=1;continue
    d=[g for g in byv[v] if ids[g][0]!=a and clean(g) and pair in order(seq[g])]
    if not d:B[v]['no_donor']+=1;continue
    B[v]['issued']+=1;B[v][detail(f,pair)]+=1
for name,T in (('fixed rule by variant',A),('LOAO per-variant rule (needs another actor repair in variant)',B)):
    print(name)
    tot=Counter()
    for v in sorted(T):
        if T[v]['issued']:print(' ',v,dict(T[v]))
        tot+=T[v]
    print('  TOTAL',dict(tot))
