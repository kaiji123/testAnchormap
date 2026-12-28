"""Verify the snapshot and independent score calculations."""
import csv, json, hashlib, numpy as np
from pathlib import Path
from scipy.stats import spearmanr
from scipy.spatial.distance import pdist
from sklearn.manifold import trustworthiness
from trials import cases
for folder,s in json.load(open('sources.json')).items():
    used={}
    for path in Path(folder).rglob('*'):
        if not path.is_file() or path.suffix in ('.pyc','.so'):continue
        rel=str(path.relative_to(folder))
        raw=path.read_bytes()
        oid=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        assert oid==s['blobs'][rel],rel
        used[rel]=oid
    print(s['repository'],s['revision'],len(used),'verified source files')
rows=list(csv.DictReader(open('results/trials.csv')))
assert len(rows)==len(set((r['data'],r['seed'],r['method']) for r in rows))==260
for name,X,y,Z in cases():
    Y=np.load('maps/'+name+'-anchor.npy')[0]
    ref=next(r for r in rows if r['method']=='anchor' and r['data']==name and r['seed']=='0')
    X=X.astype('float32')
    assert abs(float(ref['trust'])-trustworthiness(X.astype('float64'),Y,n_neighbors=10))<2e-5
    assert abs(float(ref['continuity'])-trustworthiness(Y.astype('float64'),X,n_neighbors=10))<2e-5
    assert abs(spearmanr(pdist(X),pdist(Y)).statistic-float(ref['rho']))<1e-10
    T=np.load('maps/'+name+'-tsne.npy')
    assert np.all(T==T[0])
    print(name,'passed')
def read_csv(path):
    return {(r['data_seed'],r['n']):r for r in csv.DictReader(open('results/'+path+'.csv'))}
a,b=read_csv('roll'),read_csv('threshold')
assert len(a)==len(b)==30 and len(a.keys()&b.keys())==10
for key in a.keys()&b.keys():assert all(b[key][k]==v for k,v in a[key].items())
print('Swiss roll sweep overlaps agree')
summary=list(csv.DictReader(open('results/summary.csv')))
for m in ('anchor','meridian','tsne','pca','global','off'):
    g=[r for r in summary if r['method']==m]
    assert len(g)==10
    for part in [g,[r for r in g if r['data'] in ['wine','breast','iris','digits']],[r for r in g if r['data'] not in ['noise','roll']]]:
        print(m,len(part),'cases, mean recall10 / rho / stress',np.mean([[float(r[k+'_mean']) for k in ['recall10','rho','stress']] for r in part],axis=0))
for size in sorted({int(k[1]) for k in a.keys()|b.keys()}):
    cases_at_size=[r for k,r in (a|b).items() if int(k[1])==size]
    assert len(cases_at_size)==5
    v=np.array([[float(r[k]) for k in ('ambient_rho','intrinsic_rho','recall10')] for r in cases_at_size])
    print(size,'ambient / intrinsic / recall10',v.mean(0),'intrinsic range',v[:,1].min(),v[:,1].max())
