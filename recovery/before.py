# Writes scores.csv from official/annots (run from recovery/).
import csv,itertools
from collections import Counter
from pathlib import Path
import numpy as np
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline

def vector(hist):
    d=dict(Counter(a[2]+':'+a[3] for a in hist))
    d.update(step=len(hist),detaches=sum(a[2]=='detach' for a in hist))
    for j,(start,end,verb,pair) in enumerate(hist[-3:][::-1]):
        d[f'verb{j}']=verb
        d[f'pair{j}']=pair
        d[f'time{j}']=np.log1p(end-start)
    return d

X=[];meta=[];Y=[];groups=[]
for f in sorted(Path('official/annots').glob('*.csv')):
    actor,toy=f.name.split('_')[3].split('-')
    rows=list(csv.reader(f.open()))
    chunks=[list(v) for _,v in itertools.groupby(rows,key=lambda a:a[:2])]
    for a,b in zip(chunks,chunks[1:]):assert int(a[0][1])<=int(b[0][0])
    for step in range(len(chunks)+1):
        history=[(int(a[0]),int(a[1]),a[2],'|'.join(sorted(a[3:5]))) for c in chunks[:step] for a in c]
        nxt=chunks[step] if step<len(chunks) else []
        target=any(a[2]=='attach' and a[5]=='mistake' and a[6].strip() in ('wrong order','worng order') for a in nxt)
        X.append(vector(history));Y.append(int(target));groups.append((actor,toy))
        gap=int(nxt[0][0])-history[-1][1] if history and nxt else -1
        meta.append((f.name,step,gap))
y=np.array(Y);g=np.array(groups);m=np.array([v[0] for v in meta])
assert sum(y)==163
print(len(set(m)),len(y),sum(y),'positive gaps',Counter('start' if t==0 else 'positive' if gap>0 else 'zero' for (_,t,gap),hit in zip(meta,y) if hit))
folds=np.zeros(g.shape,int)
for j in range(2):
    for k,(_,te) in enumerate(GroupKFold(5).split(X,y,g[:,j])): folds[te,j]=k

def evaluate(name,score):
    top=np.argsort(-score,kind='stable')[:100]
    print(name,'AP',round(average_precision_score(y,score),4),'top100',sum(y[top]))
    for threshold in (.1,.2,.3):
        alerts={}
        for i,s in enumerate(score):
            if s>=threshold:alerts.setdefault(m[i],i)
        ids=list(alerts.values())
        print(threshold,len(ids),int(y[ids].sum()),'hits with positive gap',sum(meta[i][2]>0 and bool(y[i]) for i in ids))
print('always after first',sum(hit for hit,(_,step,_) in zip(Y,meta) if step==1))
out={}
for name,cols in [('actor',[0]),('toy',[1]),('joint',[0,1])]:
    score=np.full(len(y),np.nan)
    for key in np.unique(folds[:,cols],axis=0):
        match=folds[:,cols]==key
        tr=np.where(~match.any(axis=1))[0];te=np.where(match.all(axis=1))[0]
        if not len(te):continue
        for j in cols:assert not set(g[tr,j])&set(g[te,j])
        model=make_pipeline(DictVectorizer(),LogisticRegression(solver='liblinear',random_state=0,max_iter=1000))
        model.fit([X[i] for i in tr],y[tr])
        score[te]=model.predict_proba([X[i] for i in te])[:,1]
    assert np.isfinite(score).all()
    evaluate(name,score);out[name]=score
with open('scores.csv','w') as f:
    w=csv.writer(f);w.writerow(['recording','step','gap','order','actor_fold','toy_fold',*out])
    for i,r in enumerate(meta):w.writerow([*r,y[i],*folds[i],*(v[i] for v in out.values())])
