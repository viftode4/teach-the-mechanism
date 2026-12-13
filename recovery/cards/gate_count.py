import sys; sys.path.insert(0,'.')
from cards import *
OPT={'light','sound module'}
def opt(rs): return frozenset(p for r in rs if r[2]=='attach' for p in (r[3].split('+')) if p in OPT)
def clean(t): return all(r[4]=='correct' for r in t)
def donors(f,gate):
    return [g for g,t in seq.items() if ids[f][1]==ids[g][1] and ids[f][0]!=ids[g][0] and order(t) and clean(t) and (not gate or opt(t)==opt(seq[f]))]
n0=sum(1 for f in seq if donors(f,0)); n1=sum(1 for f in seq if donors(f,1))
print('targets',len(seq),'clean donor ungated',n0,'gated',n1)
from check import detail,pair
from fractions import Fraction
print('--- outcomes')
ret=[f for f in seq if detail(f,pair)=='retained']
for f in ret:
    d0=donors(f,0); d1=donors(f,1)
    s=lambda D:[('cab' if pair in order(seq[g]) else 'base' if (pair[1],pair[0]) in order(seq[g]) else 'none') for g in D]
    print(ids[f],sorted(opt(seq[f])),'ungated',s(d0),'gated',s(d1))
