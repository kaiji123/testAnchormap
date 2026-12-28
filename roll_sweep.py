"""Follow-up to 1k vs 20k roll discrepancy. Nested samples, fixed mapping seed."""
import csv, sys, numpy as np
from sklearn.datasets import make_swiss_roll
from scipy.stats import spearmanr
from scipy.spatial import cKDTree
import exact_cpu
exact_cpu.use_tree()
from anchormap import AnchorMap
detail='--detail' in sys.argv
with open('results/threshold.csv' if detail else 'results/roll.csv','w') as f:
    w=csv.writer(f);w.writerow(['n','data_seed','ambient_rho','intrinsic_rho','recall10']+(['fit_geodesic','sheet','geodesic_weight'] if detail else []))
    for s in [0,1,2,3,4]:
        X,_=make_swiss_roll(20000,noise=.05,random_state=s)
        clean,t=make_swiss_roll(20000,noise=0,random_state=s)
        X=X.astype('float32')
        Z=np.c_[.5*(t*np.hypot(1,t)+np.arcsinh(t)),clean[:,1]]
        for n in ([2000,2500,3000,3500,4000,5000] if detail else [500,1000,2000,5000,10000,20000]):
            model=AnchorMap(device='cpu',random_state=0,n_jobs=4)
            Y=model.fit_transform(X[:n])
            i,j=np.random.default_rng(91).integers(n,size=(2,200000))
            i,j=i[i!=j],j[i!=j]
            def d(x):return np.linalg.norm(x[i]-x[j],axis=1)
            def nn(x):return cKDTree(x[:n]).query(x[:n],11,workers=4)[1][:,1:]
            dy=d(Y)
            vals=[n,s,spearmanr(d(X),dy).statistic,spearmanr(d(Z),dy).statistic,(nn(X)[:,:,None]==nn(Y)[:,None,:]).any(2).mean()]
            if detail:
                vals.extend(model.info_[k] for k in ('fit_geodesic','sheet','geodesic_weight'))
            w.writerow(vals);f.flush();print(*vals,flush=True)
