# usage: python3 -I firstrate.py <annots_dir>   (Assembly101 coarse "action_both" csv, label = column 6)
import glob,re,csv,collections,sys,os
recs=[]
for f in glob.glob(os.path.join(sys.argv[1],'*.csv')):
    m=re.search(r'both_(\d+)-(\w+)_(\d+)_user_id_(\d{4}-\d\d-\d\d)_(\d+)\.csv',f)
    lab=[r[5] for r in csv.reader(open(f)) if len(r)>5]
    recs.append((m.group(2),m.group(4)+m.group(5),sum(1 for l in lab if l and l!='correct')))
by=collections.defaultdict(list)
for r in recs: by[r[0]].append(r)
print('recordings',len(recs),'toy variants',len(by))
rk=collections.defaultdict(lambda:[0,0])
for v in by.values():
    for i,r in enumerate(sorted(v)):
        k=min(i,3); rk[k][0]+=1; rk[k][1]+=(r[2]==0)
for k in sorted(rk): print('recording rank',k+1 if k<3 else '4+','n',rk[k][0],'mistake-free',rk[k][1],round(rk[k][1]/rk[k][0],2))
