"""Rescore every hub in the website's group-distance demo, using its published coordinates."""
import json, csv,numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr
pairs=json.load(open('upstream/docs/why/pairs.json'))
groups=json.load(open('upstream/docs/why/groups.json'))
df=list(csv.DictReader(open('upstream/bench/results/scores.csv')))
rows=[]
for name,d in pairs.items():
    D=np.array(d['D']);n=len(D)
    for m,c in d['C'].items():
        Y=squareform(pdist(c))
        rho=spearmanr(squareform(D),squareform(Y)).statistic
        for i in range(n):
            ix=np.delete(np.arange(n),i)
            a,b=np.triu_indices(len(ix),1)
            truth=D[i,ix];mapped=Y[i,ix]
            v=(truth[a]-truth[b])*(mapped[a]-mapped[b])
            nearest=ix[mapped.argmin()]
            hit=bool(D[i,nearest]==truth.min())
            rows.append(dict(data=name,method=m,hub=d['names'][i],k=n,nearest_correct=int(hit),
                             true_nn=d['names'][ix[truth.argmin()]],map_nn=d['names'][nearest],
                             distance_ratio=D[i,nearest]/truth.min(),triplet=np.mean(v[v!=0]>0),center_rho=rho))
with open('results/gallery.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for m in pairs['mnist']['C']:
    r=[a for a in rows if a['method']==m]
    means=np.array([[np.mean([a[k] for a in r if a['data']==d]) for k in ['nearest_correct','triplet','center_rho']] for d in pairs])
    print(m,len(r),sum(a['nearest_correct'] for a in r),means.mean(0))
    if m=='AnchorMap':
        for d,(h,t,c) in zip(pairs,means):
            f=next((x for x in df if x['method']=='anchormap' and x['data']==d),None)
            print(d,h,t,c,f['centroid_spearman'] if f else '-')
        print('largest misses',sorted(r,key=lambda a:-a['distance_ratio'])[:3])
print('Supplementary group file (version unconfirmed)')
for m in groups['summary']:
    g=[r for r in groups['rows'] if r['method']==m['method']]
    print(m['method'],len(g),np.mean([r['nearest'] for r in g]),np.mean([r['triplet'] for r in g]))
