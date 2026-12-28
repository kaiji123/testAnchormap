"""Fresh CPU runs. Fixed data, 5 mapper seeds, identical features for every method."""
import sys, time, numpy as np
from pathlib import Path
from sklearn import datasets as ds
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler

def cases():
    from bench import data
    yield 'digits', *data.digits(), None
    for name,get in [('wine',ds.load_wine),('breast',ds.load_breast_cancer),('iris',ds.load_iris)]:
        X,y=get(return_X_y=True)
        yield name,StandardScaler().fit_transform(X),y,None
    n=1000
    rng=np.random.default_rng(20261228)
    Z=rng.uniform(-1,1,(n,2))
    yield 'plane',Z@np.linalg.qr(rng.normal(size=(24,2)))[0].T,None,Z
    X,t=ds.make_swiss_roll(n,noise=0,random_state=2026)
    yield 'roll',X,None,np.c_[.5*(t*np.hypot(1,t)+np.arcsinh(t)),X[:,1]]
    X,t=ds.make_s_curve(n,noise=0,random_state=2026)
    yield 'scurve',X,None,np.c_[t,X[:,1]]
    Z=rng.uniform(-1,1,(n,2))
    yield 'noisy_plane',np.c_[Z,rng.normal(0,.15,(n,48))],None,Z
    y=rng.integers(0,12,n)
    C=rng.normal(size=(12,24))
    yield 'blobs',C[y]+rng.normal(size=(n,24))*.21,y,None
    yield 'noise',rng.normal(size=(n,50)),None,None

def fit(m,x,s):
    if m=='anchor':
        from anchormap import AnchorMap
        return AnchorMap(device='cpu',random_state=s,n_jobs=4).fit_transform(x)
    if m in ('global','off'):
        from anchormap import AnchorMap
        kw=dict(preset='global') if m=='global' else dict(global_weight=0,cluster_weight=0)
        return AnchorMap(device='cpu',random_state=s,n_jobs=4,**kw).fit_transform(x)
    if m=='meridian':
        from meridian import MERIDIAN
        return MERIDIAN(device='cpu',seed=s).fit_transform(x)
    if m=='tsne':
        return TSNE(random_state=s,n_jobs=4).fit_transform(x)
    if m=='pca':
        return PCA(2,svd_solver='full').fit_transform(x)
    raise ValueError(m)

root=Path('maps')
if __name__=='__main__':
    root.mkdir(exist_ok=True)
    for m in sys.argv[1:]:
        if m in ('anchor','global','off'):
            import exact_cpu
            exact_cpu.use_tree()
        for name,X,y,Z in cases():
            t=time.perf_counter()
            X=np.asarray(X,dtype=np.float32)
            ys=[]
            for s in range(1 if m=='pca' else 5):
                Y=np.asarray(fit(m,X.copy(),s))
                assert np.isfinite(Y).all() and Y.shape==(len(X),2)
                ys.append(Y)
            if m=='anchor':
                print('repeat',name,np.array_equal(ys[0],fit(m,X.copy(),0)))
            np.save(root/f'{name}-{m}.npy',np.stack(ys))
            print(name,m,len(X),time.perf_counter()-t,flush=True)
