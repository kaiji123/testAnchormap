"""Recreate the two nested Swiss roll examples used in the PDF, checking the recorded correlations."""
import csv
import numpy as np
from sklearn.datasets import make_swiss_roll
from scipy.stats import spearmanr
import exact_cpu
from anchormap import AnchorMap
exact_cpu.use_tree()
x, t = make_swiss_roll(20000, noise=.05, random_state=0)
clean, t = make_swiss_roll(20000, noise=0, random_state=0)
arc = (t*np.hypot(1,t)+np.arcsinh(t))/2
z = np.c_[arc,clean[:,1]]
with open('results/threshold.csv') as f:
    ref = {int(r['n']):r for r in csv.DictReader(f) if r['data_seed']=='0'}
for n in (2000,3000):
    y = AnchorMap(device='cpu',random_state=0,n_jobs=4).fit_transform(x[:n].astype('float32'))
    i,j = np.random.default_rng(91).integers(n,size=(2,200000))
    i,j = i[i!=j], j[i!=j]
    def d(a):
        return np.linalg.norm(a[i]-a[j],axis=1)
    rho = spearmanr(d(z),d(y)).statistic
    print(n,rho)
    assert abs(rho-float(ref[n]['intrinsic_rho']))<1e-5
    np.savez(f'maps/roll-example-{n}.npz',y=y,arc=arc[:n])
