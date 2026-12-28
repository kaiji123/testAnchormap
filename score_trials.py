"""Independent, full-data, tie-aware pair scores. Deterministic row-order tie breaking for neighbours."""
import csv, numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.stats import rankdata
from trials import cases,root
def unit(d):
    r=rankdata(d)
    r-=r.mean()
    return r/np.linalg.norm(r)
def order(d):
    a=squareform(d)
    np.fill_diagonal(a,np.inf)
    idx=a.argsort(axis=1,kind='stable')
    ranks=np.empty_like(idx,dtype='int32')
    ranks[np.arange(len(a))[:,None],idx]=np.arange(1,len(a)+1)
    return idx[:,:50],ranks
def centers(X,y):
    return pdist([X[y==c].mean(0) for c in np.unique(y)])
def score(name,X,y,Z,methods):
    n=len(X)
    d=pdist(X)
    ref=unit(d)
    idx,ranks=order(d)
    zref=None if Z is None else unit(pdist(Z))
    cr=centers(X,y) if y is not None and len(np.unique(y))>2 else None
    for m in methods:
        maps=np.load(root/f'{name}-{m}.npy')
        for s,Y in enumerate(maps):
            dd=pdist(Y)
            j,rr=order(dd)
            a=ranks[np.arange(n)[:,None],j]
            b=rr[np.arange(n)[:,None],idx]
            def tw(near,k=10):
                return 1-2*np.maximum(near[:,:k]-k,0).sum()/(n*k*(2*n-3*k-1))
            yr=unit(dd)
            def nearest(h):
                z=squareform(h);np.fill_diagonal(z,np.inf);return z.argmin(1)
            cy=centers(Y,y) if cr is not None else None
            yield dict(data=name,method=m,seed=s,n=n,
                       **{'recall'+str(k):(a[:,:k]<=k).mean() for k in (5,10,50)},
                       trust=tw(a),continuity=tw(b),rho=ref@yr,
                       stress=np.linalg.norm(d-dd*(dd@d)/(dd@dd))/np.linalg.norm(d),
                       latent_rho=zref@yr if Z is not None else '',
                       center_rho=unit(cr)@unit(cy) if cr is not None else '',
                       nearest_center=(nearest(cr)==nearest(cy)).mean() if cr is not None else '')
if __name__=='__main__':
    import sys
    methods=sys.argv[1:] or ['anchor','meridian','tsne','pca']
    out=[]
    for name,X,y,Z in cases():
        rows=list(score(name,np.asarray(X,np.float32),y,Z,methods))
        out.extend(rows)
        print(name,len(rows),flush=True)
    with open('results/trials.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
