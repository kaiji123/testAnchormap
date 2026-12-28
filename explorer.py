"""Generate a local, self-contained view of the aggregate ranks and the fresh embeddings."""
import json,csv,numpy as np
from pathlib import Path
from trials import cases,root
Q=json.load(open('upstream/docs/results.json'))['quality']['all (180)']
df=list(csv.DictReader(open('results/trials.csv')))
M=['anchor','meridian','tsne','pca','global','off']
data={}
for name,X,y,Z in cases():
    if Z is not None:
        c=np.floor(11.99*(Z[:,0]-Z[:,0].min())/np.ptp(Z[:,0])).astype(int).tolist()
    elif y is not None:
        c=y.astype(int).tolist()
    else:
        c=[0]*len(X)
    d=data[name]=dict(c=c,panels={})
    for m in M:
        panels=d['panels'][m]=[]
        for s,Y in enumerate(np.load(root/f'{name}-{m}.npy')):
            Y=Y.astype(float)
            norm=(Y-(Y.max(0)+Y.min(0))/2)/np.ptp(Y,axis=0).max()
            scores=next(r for r in df if r['data']==name and r['method']==m and int(r['seed'])==s)
            panels.append(dict(xy=np.rint(500+940*norm).astype(int).ravel().tolist(),
                              values=[f'{float(scores[k]):.3f}' if scores[k] else '—' for k in ('recall10','rho','latent_rho','stress')]))
assert len(df)==260
payload=json.dumps(dict(q=Q,d=data),separators=(',',':'),allow_nan=False)
Path('Explorer.html').write_text(Path('explorer.template').read_text().replace('DATA_INSERT',payload))
