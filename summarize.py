import numpy as np,csv,sys
df=list(csv.DictReader(open(sys.argv[1] if len(sys.argv)>1 else 'results/trials.csv')))
keys=list(df[0])[4:]
names=list(dict.fromkeys(r['data'] for r in df))
methods=list(dict.fromkeys(r['method'] for r in df))
with open('results/summary.csv','w') as f:
    w=csv.writer(f)
    w.writerow(['data','method']+[k+'_'+v for k in keys for v in ('mean','sd')])
    means=[]
    for d in names:
        print(d,' '.join(keys))
        per=[]
        for m in methods:
            sub=[r for r in df if r['data']==d and r['method']==m]
            x=np.array([[float(r[k] or 'nan') for k in keys] for r in sub])
            assert len(x)==(1 if m=='pca' else 5)
            v=x.mean(0)
            per.append(v)
            print(m,*[f'{t:.4f}' for t in v], 'rho range',round(x[:,5].min(),4),round(x[:,5].max(),4))
            w.writerow([d,m]+[round(y,7) if np.isfinite(y) else '' for y in np.c_[v,x.std(0)].flat])
        means.append(per)
    a=np.array(means)
    for i,m in enumerate(methods):
        print(m,'means',np.nanmean(a[:,i],0).round(4),'A higher',(a[:,0]>a[:,i]+1e-10).sum(0))
