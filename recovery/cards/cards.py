"""One conditional instruction at setup. Standard library only."""
import csv
from collections import Counter
from pathlib import Path

fold={r['recording']:(r['actor_fold'],r['toy_fold']) for r in csv.DictReader(open('../scores.csv'))}
ids={f:f.split('_')[3].split('-') for f in fold}
def read(f):
    return [(int(s),int(e),v,'+'.join(sorted((a,b))),l,m.strip()) for s,e,v,a,b,l,m in ((r+[''])[:7] for r in csv.reader(open(Path('../official/annots')/f)))]
seq={f:read(f) for f in fold}
def good(r):return r[2]=='attach' and r[4]=='correct'
def wrong(r):return r[2]=='attach' and r[4]=='mistake' and r[5] in ('wrong order','worng order')
def first(rs):
    return next((i for i,r in enumerate(rs) if wrong(r)),None)
def repairs(rs):
    i=first(rs)
    if i is None:return set()
    b=rs[i][3]
    j=next((k for k,r in enumerate(rs) if k>i and r[3]==b and r[2] in ('attach','detach')),None)
    if j is None or rs[j][2]!='detach':return set()
    h=next((k for k,r in enumerate(rs) if k>j and r[3]==b and r[2] in ('attach','detach')),None)
    if h is None or not good(rs[h]):return set()
    prior={r[3] for r in rs[:i] if r[2]=='attach'}
    return {(r[3],b) for r in rs[j+1:h] if good(r) and r[3] not in prior and rs[j][1]<=r[0] and r[1]<=rs[h][0]}
def order(rs):
    pos={}
    for r in rs:
        if good(r):pos.setdefault(r[3],r[:2])
    return {(a,b):(j,j-i) for i,a in enumerate(pos) for j,b in enumerate(pos) if i<j and pos[a][1]<=pos[b][0]}
from functools import cache
order=cache(order)
repairs=cache(repairs)
seq={f:tuple(rs) for f,rs in seq.items()}
@cache
def counts(train):
    freq,fix,reverse=Counter(),Counter(),Counter()
    for f in train:
        i=first(seq[f])
        if i is not None:freq[seq[f][i][3]]+=1
        fix.update(repairs(seq[f]))
        reverse.update((b,a) for a,b in order(seq[f]))
    return freq,fix,reverse
def judge(rs,p):
    a,b=p
    k=next((i for i,r in enumerate(rs) if r[2]=='attach' and r[3]==b),None)
    if k is None:return 'unseen'
    if any(r[2]=='attach' and r[3]==a and r[0]<rs[k][1] for r in rs):return 'prior_or_tied'
    if good(rs[k]):return 'conflict' if (b,a) in order(rs) else 'correct_without'
    if first(rs)!=k:return 'other'
    return 'repair' if p in repairs(rs) else 'target_only'
def run():
    table=[]
    for f,(actor,toy) in ids.items():
        donors=[g for g,(u,t) in ids.items() if t==toy and u!=actor and order(seq[g])]
        for g in donors:
            train=[h for h in fold if all(x!=y for x,y in zip(fold[f],fold[h])) and ids[h][0]!=ids[g][0]]
            freq,fix,reverse=counts(tuple(train))
            opts=order(seq[g])
            early=lambda p:(*opts[p],p)
            risk=lambda p:(-freq[p[1]],early(p))
            learned=min(opts,key=lambda p:(-fix[p],risk(p)))
            veto=min((p for p in opts if fix[p] and not reverse[p]),key=lambda p:(-fix[p],risk(p)),default=None)
            for method,p in [("veto",veto),("twice",learned if fix[learned]>=2 else None),("thrice",learned if fix[learned]>=3 else None),("early",min(opts,key=early)),('risk',min(opts,key=risk)),('transfer',learned),('supported',learned if fix[learned] else None)]:
                table.append([f,g,int(all(r[4]=='correct' for r in seq[g])),1/len(donors),method,*(p or ('','')),fix[p],judge(seq[f],p) if p else 'silent'])
    with open('decisions.csv','w') as stream:
        w=csv.writer(stream)
        w.writerow('target donor clean weight method before after support result'.split())
        w.writerows(table)
    print('first errors, repairs, unique repair',sum(first(s)!=None for s in seq.values()),sum(bool(repairs(s)) for s in seq.values()),sum(len(repairs(s))==1 for s in seq.values()))
    for clean in (False,True):
        for method in ("veto","twice","thrice","early",'risk','transfer','supported'):
            rows=[r for r in table if r[4]==method and (not clean or r[2])]
            n=Counter(r[0] for r in rows)
            score=Counter()
            for r in rows:score[r[-1]]+=1/n[r[0]]
            print('clean' if clean else 'all',method,len(n),len(rows),{k:round(v,3) for k,v in sorted(score.items())})
    return table
if __name__=='__main__':run()
