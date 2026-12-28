"""Fresh fits on the large 3-feature benchmark shapes, plus 3D and Digit checks."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
from sklearn.datasets import make_s_curve,make_swiss_roll
from bench import data
from anchormap import AnchorMap
import exact_cpu
exact_cpu.use_tree()
def check(name,X,Z,dim):
    Y=AnchorMap(device='cpu',random_state=0,n_jobs=4,n_components=dim).fit_transform(X)
    n=len(X)
    assert Y.shape==(n,dim) and np.isfinite(Y).all()
    np.save('maps/check-'+name+'-'+str(dim)+'.npy',Y)
    q=np.random.default_rng(0).choice(n,min(n,5000),replace=False)
    def nn(x):
        return cKDTree(x).query(x[q],11,workers=4)[1][:,1:]
    lcmc=(nn(X)[:,:,None]==nn(Y)[:,None,:]).any(2).mean()-10/(n-1)
    i,j=np.random.default_rng(91).integers(n,size=(2,200000))
    i,j=i[i!=j],j[i!=j]
    def d(x):
        return np.linalg.norm(x[i]-x[j],axis=1)
    print(name,dim,'LCMC',lcmc,'distance rho',spearmanr(d(X),d(Y)).statistic,'latent rho',spearmanr(d(Z),d(Y)).statistic if Z is not None else '-',flush=True)
for name,gen in [('scurve',make_s_curve),('swissroll',make_swiss_roll)]:
    X,_=getattr(data,name)()
    clean,t=gen(len(X),noise=0,random_state=0)
    arc=t if name=='scurve' else .5*(t*np.hypot(1,t)+np.arcsinh(t))
    check(name,X,np.c_[arc,clean[:,1]],2)
check('digits',data.digits()[0],None,3)
