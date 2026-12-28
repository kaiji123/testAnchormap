"""Recompute the CSV benchmark, check the website and quantify sensitivity."""
import itertools, json, csv, numpy as np
from pathlib import Path
from scipy.stats import rankdata, binomtest
base=Path('upstream/bench')
site=json.load(open('upstream/docs/results.json'))
q=site['quality']['all (180)']
df=list(csv.DictReader(open(base/'results/scores.csv')))
metrics=list(df[0])[2:]
short=['LCMC','kNN10','trust','cont','Spear','DEMaP','centr']
ms=sorted({r['method'] for r in df})
names=['AnchorMap' if m=='anchormap' else m for m in ms]
ds=(base/'datasets180.txt').read_text().split()
old=(base/'datasets71.txt').read_text().split()
assert len(set(ds))==180 and len(old)==71 and len(ms)==14
b={(r['data'],r['method']):[float(v or 'nan') for v in list(r.values())[2:]] for r in df}
assert len(b)==len(df)
print(len(df),'rows, missing',set(itertools.product(ds,ms))-set(b))
ds=[d for d in ds if all((d,m) in b for m in ms)]
x=np.array([[b[d,m] for m in ms] for d in ds])
def summary(x):
    r=np.nanmean(rankdata(-x,axis=1,nan_policy='omit'),0)
    return np.c_[r.mean(1),r[:,:4].mean(1),r[:,4:].mean(1)]
print('CSV 179, all/local/global')
for v,m in sorted(zip(summary(x).tolist(),ms)):print(m,np.round(v,4))
target=np.array([[q[m][k] for k in metrics] for m in names])
errors=[np.max(abs(np.nanmean(np.delete(x,i,axis=0),0)-target)) for i in range(len(ds))]
i=int(np.argmin(errors))
print('Omitted for site',ds[i],errors[i],'second-best max error',sorted(errors)[1])
assert errors[i]<1e-10
x=np.delete(x,i,axis=0);ds.pop(i)
assert np.all(np.isnan(x)==np.isnan(x[:,0:1]))
r=rankdata(-x,axis=1,nan_policy='omit')
n=np.isfinite(x[:,0]).sum(0)
assert np.all(n==[178]*6+[134])
print('Valid counts',n)
print('Known shared ranks, 14 on 178',summary(x)[0])
for m in ms[1:]:
    i=ms.index(m)
    w=((x[:,0]>x[:,i])+.5*(x[:,0]==x[:,i])).sum(0)
    if m in site['ranks']['wins']:
        assert np.all(w==[site['ranks']['wins'][m][k] for k in short])
def site_ranks(group):
    return np.array([[group[m][k+'_rank'] for k in metrics] for m in names+['meridian']])
R=site_ranks(q)
# Adding one competitor increases each old rank by 1 for a loss or 0.5 for a tie.
loss=(R[:-1]-np.nanmean(r,0))*n
assert np.allclose(loss*2,(loss*2).round()) and np.allclose(15-loss.sum(0)/n,R[-1])
loss=loss.round(3)
print('Implied MERIDIAN wins vs AnchorMap',loss[0])
assert np.allclose(n-loss[0],[site['ranks']['wins']['meridian'][k] for k in short])
for i,m in enumerate(names+['meridian']):
    got=[R[i].mean(),R[i,:4].mean(),R[i,4:].mean()]
    assert np.allclose(got,[site['ranks']['rows'][m][k] for k in ['all','local','global']],atol=.000501)
print('Aggregate rank math checks out for all 15 methods')
for group,table in site['quality'].items():
    T=site_ranks(table)
    print(group,'overall ranks A/M',T.mean(1)[[0,-1]],'A-M mean differences',np.round([table['AnchorMap'][k]-table['meridian'][k] for k in metrics],6))
print('LCMC / recall correlation of ranks within datasets',np.corrcoef(r[:,:,0].ravel(),r[:,:,1].ravel())[0,1])
print('A/M ranks and winner by subset')
for label,keep in [('all',range(7)),('global',[4,5,6]),('local',[0,1,2,3]),('trust+continuity',[2,3]),('LCMC+rho',[0,4]),('global w/o graph',[4,6]),('no LCMC',[1,2,3,4,5,6]),('no recall',[0,2,3,4,5,6]),('neither overlap',[2,3,4,5,6]),('without DEMaP',[0,1,2,3,4,6]),('no labels',range(6))]:
    avg=R[:,list(keep)].mean(1)
    print(label,np.round(avg[[0,-1]],4),(names+['meridian'])[avg.argmin()],avg.min())
print('leave-one-out winners',[(names+['meridian'])[np.delete(R,j,axis=1).mean(1).argmin()] for j in range(7)])
print('ARI position mean,rank',1+sum(a['ari']>q['AnchorMap']['ari'] for a in q.values()),1+sum(a['ari_rank']<q['AnchorMap']['ari_rank'] for a in q.values()))
print('ARI',[(k,round(v['ari'],4)) for k,v in q.items()])
print('two-sided sign test, most conservative over compatible ties, nominal only')
for k,w,N in zip(short,loss[0],n):
    # At equal win credits, replacing a tie by half of each win maximizes the p-value.
    p=max(binomtest(round(w-t/2),int(N-t)).pvalue for t in range(int(round(2*w))%2,int(round(2*min(w,N-w)))+1,2))
    print(k,p,min(1,7*p))
a=x[:,0,:]
for axis in [0,1]:
    both=x[:,:,[axis,4]]; diff=both[:,1:]-both[:,0:1]
    dominated=(diff>=0).all(2)&(diff>0).any(2)
    print('axes',metrics[axis],'+rho: dominated',dominated.any(1).sum(),'A best both',((diff<=0).all((1,2))).sum(),'counts by rival',dict(zip(ms[1:],dominated.sum(0).tolist())))
    if axis==0:
        print('examples',[(ds[i],ms[j+1],both[i,0],both[i,j+1]) for i,j in zip(*np.where(dominated))][:5])
print('metric, n, wins, ties, losses, mean delta, median delta, paired 95% bootstrap interval for mean')
rng=np.random.default_rng(128491)
# Resample whole datasets with replacement, preserving pairings and missing labels.
weights=rng.multinomial(len(ds),np.full(len(ds),1/len(ds)),size=20000).astype(float)
def boot(z):
    return weights@np.nan_to_num(z)/(weights@np.isfinite(z).astype(float))
with open('results/paired.csv','w') as f:
    w=csv.writer(f);w.writerow(['competitor','metric','n','wins','ties','losses','mean_delta','median_delta','lo','hi'])
    for j,m in enumerate(ms[1:],1):
        diff=a-x[:,j];ci=np.percentile(boot(diff),[2.5,97.5],axis=0)
        dr=r[:,0]-r[:,j];bs=boot(dr)
        print(m,'rank gap (lower better)',np.nanmean(dr,0).mean(),np.percentile(bs.mean(1),[2.5,97.5]))
        for k,key in enumerate(metrics):
            v=diff[:,k]
            row=[m,key,n[k],(v>0).sum(),(v==0).sum(),(v<0).sum(),np.nanmean(v),np.nanmedian(v),*ci[:,k]]
            w.writerow(row)
            if m in ['tsne','umap','ncvisplus','pca']:print(m,key,np.round(row[2:],6))
print('Drop nx_mfactors',summary(np.delete(x,ds.index('nx_mfactors'),axis=0))[[0,5]])
for split in ['old','new','nx','d2_sc','d2_syn','d2_tab','d2_ts','d2_img','d2_emb']:
    mask=[d in old if split=='old' else d not in old if split=='new' else d.startswith(split+'_') for d in ds]
    avg=np.nanmean(r[mask],0).mean(1)
    print(split,sum(mask),'AM, top two',round(avg[0],3),[(ms[i],round(float(avg[i]),3)) for i in avg.argsort()[:2]])
tw=list(csv.DictReader(open(base/'results/timing_warm.csv')))
for m in sorted(set(s['method'] for s in tw)):
    t=[s for s in tw if s['method']==m]
    print('time',m,len(t),np.median([float(s['seconds']) for s in t]),'best of 2',sum(s['runs']=='2' for s in t),'site differences',sum(float(s['seconds'])!=site['timing'][s['data']]['methods'][m]['s'] for s in t))
