"""Concordance within repeated attachment strata. No video, no training."""
import csv
from collections import Counter, defaultdict
from pathlib import Path
from fractions import Fraction
from itertools import product

def read():
    for path in sorted(Path('official/annots').glob('*.csv')):
        toy=path.name.split('_')[3].split('-')[1]
        rows=list(csv.reader(path.open()))
        count=Counter()
        for i,r in enumerate(rows):
            if r[2]!='attach':continue
            pair=tuple(sorted(r[3:5]))
            count[pair]+=1
            if r[5] not in ('correct','mistake'):continue
            prev=i>0 and rows[i-1][2]=='detach'
            future=i+1<len(rows) and rows[i+1][2]=='detach'
            interior=(0<i<len(rows)-1 and int(rows[i-1][1])<=int(r[0])
                      and int(r[1])<=int(rows[i+1][0]))
            yield dict(seq=path.name,toy=toy,pair=pair,rank=count[pair],prev=prev,
                       future=future,interior=interior,bad=r[5]=='mistake',index=i)

def analyze(rows,keys):
    groups=defaultdict(list)
    for x in rows:groups[tuple(x[k] for k in keys)].append(x)
    mixed=[]
    for group in groups.values():
        bad=[r for r in group if r['bad']]
        good=[r for r in group if not r['bad']]
        if good and bad:mixed.append((bad,good))
    print(' '.join(keys),len(mixed),'mixed strata',sum(len(b) for b,g in mixed),'errors',sum(len(g) for b,g in mixed),'correct')
    for cue in ('prev','future'):
        total=Counter()
        net=[]
        for bad,good in mixed:
            votes=Counter(b[cue]-g[cue] for b,g in product(bad,good))
            total.update(votes)
            net.append(Fraction(votes[1]-votes[-1],len(bad)*len(good)))
        print(cue,'wins ties losses',total[1],total[0],total[-1],
              'equal-stratum concordance',round(float((1+sum(net)/len(net))/2),4))
    if 'seq' in keys:
        for earlier in (True,False):
            votes=Counter(b['future']-g['future'] for bad,good in mixed for b,g in product(bad,good)
                          if (b['index']<g['index'])==earlier)
            print('error first',earlier,votes[1],votes[0],votes[-1])

if __name__=='__main__':
    data=list(read())
    assert len(data)==3251 and sum(r['bad'] for r in data)==335
    assert sum(r['future'] for r in data)==498
    for interior in (False,True):
        rows=[r for r in data if not interior or r['interior']]
        print('interior only',interior,len(rows))
        for keys in [('seq','pair'),('toy','pair','rank'),('toy','pair','rank','prev')]:
            analyze(rows,keys)
