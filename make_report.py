"""Generate a vector PDF using the saved audit results. Run from the repository root."""
import csv, json, os
from pathlib import Path
import numpy as np
import pymupdf as pdf

D=pdf.open()
W,H=612,792
fontpath=Path(os.environ.get("REPORT_FONTS","/System/Library/Fonts/Supplemental"))
files={k:str(fontpath/(v+'.ttf')) for k,v in dict(A='Arial',B='Arial Bold',G='Georgia',GB='Georgia Bold').items()}
fonts={k:pdf.Font(fontfile=f) for k,f in files.items()}
def rgb(s):
    return tuple(int(s[i:i+2],16)/255 for i in [0,2,4])
navy=rgb('122D40'); ink=rgb('243D4C'); sub=rgb('475F6E'); teal=rgb('00786D'); rust=rgb('AC4A24')
pale=rgb('E7F4F0'); light=rgb('F2F5F6'); border=rgb('D0DBDF'); grey=rgb('8096A3'); white=(1,1,1)
def line(x,y,x2,y2,c=border,w=.7):
    p.draw_line((x,y),(x2,y2),color=c,width=w)
def box(x,y,w,h,c):p.draw_rect((x,y,x+w,y+h),color=None,fill=c)
def dot(x,y,r,c):p.draw_circle((x,y),r,color=None,fill=c)
def length(t,s,f):return fonts[f].text_length(str(t),fontsize=s)
def text(x,y,t,s=10.6,f='A',c=ink,align='left'):
    w=length(t,s,f)
    x-=w*{'left':0,'right':1,'center':.5}[align]
    assert x>10 and x+w<602,(x,y,t,w)
    p.insert_text((x,y),str(t),fontname='Rpt'+f,fontsize=s,color=c)
def para(x,y,t,w=516,s=11.2,lead=16,c=ink,f='A',limit=None):
    row=''
    for word in t.split():
        trial=(row+' '+word).strip()
        if length(trial,s,f)>w:
            text(x,y,row,s,f,c); y+=lead;row=word
        else:row=trial
    text(x,y,row,s,f,c)
    if limit is not None and y>limit:print('review page',len(D),round(y-limit,1),'below intended margin',row)
    return y
def start(topic,title):
    global p
    p=D.new_page(width=W,height=H)
    for k,f in files.items():p.insert_font(fontname='Rpt'+k,fontfile=f)
    box(48,33,10,10,teal)
    text(66,42,'ANCHORMAP   /   INDEPENDENT AUDIT',9,'B',navy)
    text(564,42,topic.upper(),9,'B',teal,'right');line(48,56,564,56)
    text(48,101,title,26,'G',navy)
    line(48,748,564,748);text(48,767,'28 DEC 2026     /     ANCHORMAP 0.3.0',8.4,'B',sub)
    text(564,767,f'{len(D):02d}    /    06',9,'B',teal,'right')
def h(y,t):text(48,y,t,15,'GB',navy)
def note(y,t,limit=None):return para(48,y,t,s=9.6,lead=13.7,c=sub,limit=limit)
def callout(y,ht,heading,t):
    box(48,y,516,ht,pale);box(48,y,3,ht,teal)
    text(63,y+22,heading,11.3,'B',teal)
    para(63,y+42,t,485,10.6,14.4,ink,limit=y+ht-10)
def table(y,heads,rows,cols,rh=24,accent=(0,),size=10.4):
    box(48,y,516,24,navy)
    for j,(s,x) in enumerate(zip(heads,cols)):
        text(x,y+16,s,9,'B',white,'right' if j else 'left')
    for i,r in enumerate(rows):
        yy=y+24+i*rh
        if i in accent:box(48,yy,516,rh,pale)
        elif i%2:box(48,yy,516,rh,light)
        for j,(s,x) in enumerate(zip(r,cols)):
            f='B' if i in accent else 'A'
            if j:assert x-length(s,size,f)>cols[j-1]+3,(r,s)
            text(x,yy+rh/2+3.6,s,size,f,teal if i in accent else ink,'right' if j else 'left')
    line(48,yy+rh,564,yy+rh)
def rows(name):
    with open('results/'+name+'.csv') as f:return list(csv.DictReader(f))
q=json.loads(Path('upstream/docs/results.json').read_text())['quality']['all (180)']
paired=rows('paired');summary=rows('summary')
start('01    Executive summary','How well does AnchorMap hold up?')
para(48,137,'AnchorMap preserves broad distance order much better than default UMAP and openTSNE. Its lead over MERIDIAN is small, and a high overall score can still hide mistakes about which groups are closest.',s=13.5,lead=19,f='G',limit=195)
h(230,'The published comparison at default settings')
note(250,'Each dot represents one of 15 methods averaged over 178 datasets. Higher is better on both axes. [1, 2]')
x0,x1,y0,y1=91,541,482,283
X=lambda v:x0+(v-.08)/.4*(x1-x0)
Y=lambda v:y0-(v-.4)/.4*(y0-y1)
for a in [.4,.5,.6,.7,.8]:
    line(x0,Y(a),x1,Y(a));text(82,Y(a)+3,f'{a:.1f}',9,'A',sub,'right')
for a in [.1,.2,.3,.4,.45]:
    line(X(a),y0,X(a),y0+4,grey);text(X(a),y0+16,f'{a:.2f}',9,'A',sub,'center')
text(91,274,'Distance rank correlation',9,'B',sub)
text(316,517,'Neighbour overlap above chance (LCMC at 10)',9.3,'B',sub,'center')
labels={'AnchorMap':('AnchorMap',-19,-19),'meridian':('MERIDIAN',-10,15),'ncvisplus':('NCVis+',-9,3),'tsne':('openTSNE',-10,-5),'umap':('UMAP',-10,6),'pca':('PCA',10,3),'dreams':('DREAMS',-9,3)}
for m,a in q.items():
    if m not in labels:dot(X(a['lcmc_raw']),Y(a['spearman']),3.4,grey)
for m,(label,dx,dy) in labels.items():
    x,y=X(q[m]['lcmc_raw']),Y(q[m]['spearman'])
    c=teal if m=='AnchorMap' else rust if m=='meridian' else navy
    if m in ['AnchorMap','meridian']:
        line(x,y,x+dx+2,y+dy-2,c,.85)
        dot(x,y,5.3,c);dot(x,y,2,white)
    else:dot(x,y,3.8,c)
    text(x+dx,y+dy,label,9.3,'B',c,'left' if dx>0 else 'right')
line(48,539,564,539)
for x,v,t in [(48,'177 / 178','Datasets where AnchorMap beat openTSNE on distance order.'),(228,'101 / 174','Groups whose closest group the map identified correctly.'),(406,'260','New 2-D maps from ten real and synthetic test cases.')]:
    text(x,571,v,20,'G',teal);para(x,591,t,154,10.4,14,ink,limit=624)
callout(652,78,'Practical recommendation','Use AnchorMap to explore structure. Check important group relationships in the input data and compare MERIDIAN on a representative sample before choosing a default.')
start('02    Published benchmark','A first-place result with a small lead')
para(48,131,'The website ranks AnchorMap first overall and first globally. For local structure, openTSNE leads. Recalculating the seven-score average from the published metric ranks gives 3.741 for AnchorMap and 3.947 for MERIDIAN. Lower ranks are better. [1, 2]',limit=176)
h(206,'What the nearest competitor changes')
metrics=['lcmc_raw','knn10','trust','cont','spearman','demap','centroid_spearman']
keys=['LCMC','kNN10','trust','cont','Spear','DEMaP','centr']
wins=json.loads(Path('upstream/docs/results.json').read_text())['ranks']['wins']['meridian']
names=['Neighbour overlap (LCMC)','Recall at 10','Trustworthiness','Continuity','Distance correlation','Graph distances (DEMaP)','Class-centre order']
body=[]
for i,k in enumerate(metrics):
    n=134 if i==6 else 178
    w=wins[keys[i]]
    body.append([names[i],f"{q['AnchorMap'][k]:.5f}",f"{q['meridian'][k]:.5f}",f'{w:g}',f'{n-w:g}'])
table(222,['Mean score','AnchorMap','MERIDIAN','AM wins','MER wins'],body,[57,309,401,475,554],23,(4,5))
note(426,'Higher scores are better. AM and MER refer to AnchorMap and MERIDIAN. Ties count as half a win for each. Only 134 datasets have valid centre scores. Other rows use 178.',limit=448)
h(477,'How robust is the ranking?')
para(48,500,'AnchorMap stays first after dropping any one metric, or both neighbourhood overlap metrics together. The latter two produce nearly identical rankings (correlation 0.983).',limit=535)
para(48,548,'The website plots mean LCMC and mean distance correlation. AnchorMap leads both by 0.000565 and 0.005665 respectively. Averaging the ranks of just those two metrics instead puts MERIDIAN first, 2.334 versus 2.371. This is a different scoring rule.',limit=598)
callout(633,96,'What the available rows can establish','The raw file omits MERIDIAN, so we cannot estimate a paired confidence interval for the overall lead. Of the 13 rivals with raw scores, only DREAMS beat AnchorMap on both plotted measures on the same dataset, twice in 178 cases. The best trade-off after tuning remains open.')
start('03    Evidence quality','What the raw data support')
para(48,131,'The audit checked 2,519 score rows and recomputed per-dataset ranks with tied scores sharing a rank. The raw file yields 179 complete datasets. Removing one additional dataset reproduces all 98 shared website averages to numerical precision. [2, 3]',limit=176)
h(208,'Paired differences in distance correlation')
note(228,'AnchorMap minus each baseline. Bars show 95% bootstrap intervals for the mean difference.')
a=190;b=446
xx=lambda z:a+(b-a)*z/.35
for v in [0,.1,.2,.3]:
    line(xx(v),257,xx(v),383,border if v else grey)
    text(xx(v),399,f'{v:.1f}',9,'A',sub,'center')
text(48,250,'Baseline',9,'B',sub);text(554,250,'AM wins / 178',9,'B',sub,'right')
for i,(k,m) in enumerate([('umap','UMAP'),('tsne','openTSNE'),('pca','PCA'),('ncvisplus','NCVis+')]):
    r=next(d for d in paired if d['metric']=='spearman' and d['competitor']==k)
    lo,md,hi=[float(r[t]) for t in ('lo','mean_delta','hi')]
    y=272+i*32;text(48,y+4,m,10.5,'B',ink);text(169,y+4,f'+{md:.3f}',10.5,'B',teal,'right')
    line(xx(lo),y,xx(hi),y,teal,2.4);dot(xx(md),y,4.7,teal)
    text(554,y+4,r['wins']+' / 178',10.6,'A',ink,'right')
note(422,'The audit resampled whole datasets 20,000 times, preserving pairs. The intervals reflect uncertainty from dataset mix, conditional on the published runs. Related datasets and seed variation limit inference.',limit=454)
h(486,'Winning more often and winning by more')
para(48,510,'NCVis+ beat AnchorMap on 98 of 178 datasets. Its larger losses gave AnchorMap the higher mean. The median difference was -0.003. A user who values consistent wins may reach a different decision from one who values average improvement.',limit=559)
para(48,580,'Local measures also disagree. AnchorMap beat openTSNE on recall at ten in 99 cases, but openTSNE won trustworthiness in 116. UMAP won continuity in 146. Trustworthiness penalises false neighbours. Continuity penalises lost neighbours.',limit=630)
callout(642,88,'A correction in AnchorMap’s favour','The page credits MERIDIAN with 106 class-centre wins. That equals 178 minus 72, counting all 44 missing scores against AnchorMap. The rank changes confirm 62 win credits for MERIDIAN and 72 for AnchorMap on the 134 valid cases.')
start('04    New CPU experiments','Nearly even on four real datasets')
para(48,131,'On Digits, Wine, Breast Cancer and Iris, mean distance correlation was 0.8277 for AnchorMap and 0.8283 for MERIDIAN. Recall at ten was 0.6130 and 0.6129. These four datasets offer little reason to choose one method over the other.',limit=180)
h(207,'Results across all ten cases')
note(227,'Six synthetic cases add flat and noisy planes, two folded surfaces, Gaussian clusters and pure noise.')
models=['anchor','meridian','tsne','pca','global','off']
body=[]
for m,display in zip(models,['AnchorMap','MERIDIAN','scikit-learn t-SNE','PCA','AnchorMap global preset','Both global weights off']):
    vals=[np.mean([float(r[k+'_mean']) for r in summary if r['method']==m]) for k in ['recall5','recall10','recall50','rho','stress']]
    body.append([display]+[f'{v:.3f}' for v in vals])
table(247,['Configuration','Recall 5','Recall 10','Recall 50','Distance ρ','Stress'],body,[57,271,339,411,489,553],24)
note(435,'Recall is the fraction of true neighbours retained at each scale. Spearman ρ measures distance order. Stress measures relative distance error after fitting one scale factor. Lower stress is better.',limit=468)
h(495,'Why the test cases matter')
para(48,518,'AnchorMap led MERIDIAN on distance order in six cases, on recall at five in nine and on recall at ten in three. Excluding the Swiss roll and pure noise after inspection reduced its mean distance lead from 0.0357 to 0.0012. That sensitivity check shows how much the mix matters.',limit=576)
para(48,598,'PCA had lower stress than AnchorMap on nine cases. On a 2-D plane rotated into 24 dimensions, PCA kept every top-ten neighbour. AnchorMap kept 89.8%, even with distance correlation of 0.998.',limit=644)
callout(645,87,'What the anchors contribute','Turning off both global weights lowered distance correlation in all ten cases and raised recall at ten in eight. The optimiser schedule also changed, so the effect of anchors alone is uncertain.')
start('05    Swiss roll experiment','Sample density can change the map')
para(48,130,'A Swiss roll is a sheet curled into a spiral. Two points on adjacent turns can be close in space but far apart along the sheet. AnchorMap switched which geometry it preserved as more samples were added.',limit=171)
palette=[rgb(hx) for hx in ['263B73','295D98','227FA3','169689','42A56A','89B53C','C5AF2A','E89227','D35C28','AF3546']]
for x,n,score in [(48,2000,'0.429'),(316,3000,'0.999')]:
    yy=194
    text(x,184,f'{n:,} points',11.5,'B',navy);text(x+248,184,'Sheet ρ = '+score,10.3,'B',teal,'right')
    box(x,yy,248,144,light)
    a=np.load(f'maps/roll-example-{n}.npz');points=a['y'].astype(float);arc=a['arc']
    # Align the longest axis with the long dimension of the frame. Only rotation and uniform scaling.
    points-=points.mean(0)
    z=points@np.linalg.svd(points,full_matrices=False)[2].T
    if np.corrcoef(arc,z[:,0])[0,1]<0:z[:,0]*=-1
    z-=(z.max(0)+z.min(0))/2;z*=min(230/np.ptp(z[:,0]),128/np.ptp(z[:,1]))
    bands=np.clip((10*(arc-arc.min())/np.ptp(arc)).astype(int),0,9)
    for k,color in enumerate(palette):
        shape=p.new_shape()
        for u,v in z[bands==k]:
            shape.draw_rect(pdf.Rect(x+124+u-.72,yy+72+v-.72,x+124+u+.72,yy+72+v+.72))
        shape.finish(color=None,fill=color);shape.commit()
note(356,'The same data draw and mapper seed, with 1,000 more points at right. Colour follows position along the sheet from blue to red. Each map is rotated and uniformly scaled for display.',limit=383)
h(407,'Five independent draws confirm the switch')
sweep={(int(r['n']),r['data_seed']):r for r in rows('roll')+rows('threshold')}
body=[]
for n in (1000,2000,2500,3000,5000,20000):
    vals=np.array([[float(sweep[n,str(i)][key]) for key in ['ambient_rho','intrinsic_rho','recall10']] for i in range(5)])
    body.append([f'{n:,}']+[f'{v:.4f}' for v in vals.mean(0)]+[f'{vals[:,1].min():.4f} to {vals[:,1].max():.4f}'])
table(421,['Points','3-D distance ρ','Sheet ρ','Recall 10','Sheet ρ range'],body,[57,228,311,399,554],21,(2,))
para(48,599,'At 2,500 points the software selected the sheet in three of five draws. It did so in all five at 3,000 points and none at 2,000. The switch reflects a built-in test of how well graph distances fit a plane. Its threshold depends on the data. [5]',limit=651)
note(676,'Each sample is a prefix of a 20,000-point draw with noise 0.05. The mapper seed stays at zero. The audit used roughly 200,000 pairs per fit and the clean sheet’s exact arc length and height. In a separate clean 1,000-point test, sheet ρ averaged 0.382 for AnchorMap, 0.747 for MERIDIAN and 0.913 for scikit-learn t-SNE.',limit=731)
start('06    Interpretation and sources','Check the nearest group directly')
para(48,131,'In the website’s nested-cluster example, AnchorMap preserved 90% of relative group comparisons, but identified the nearest group for only 8 of 24 groups. Broad ordering is easier than picking the single closest neighbour. [4]',limit=171)
gallery=rows('gallery')
body=[]
for m in ['AnchorMap','NCVis+','PCA','UMAP','t-SNE']:
    g=[r for r in gallery if r['method']==m]
    vals=[np.mean([np.mean([float(r[k]) for r in g if r['data']==d]) for d in sorted({r['data'] for r in g})]) for k in ['nearest_correct','triplet']]
    body.append([m,str(sum(int(r['nearest_correct']) for r in g))+' / '+str(len(g))]+[f'{100*v:.1f}%' for v in vals])
table(191,['Demo method','Correct nearest group','Mean nearest accuracy','Mean pair ordering'],body,[57,269,417,553],20,(0,))
note(334,'Counts pool 174 groups. The two percentages weight each of the 15 selected datasets equally. The audit used the published rounded group centres and excluded ties from pair comparisons.',limit=365)
h(388,'Methods and limits')
para(48,411,'The audit averaged five seeds per configuration within each case, with one deterministic PCA fit. Scikit-learn t-SNE returned the same coordinates across seeds. Fixed-seed AnchorMap repeats were bitwise identical on all ten cases with four CPU threads.',s=10.6,lead=14.5,limit=456)
para(48,469,'The Apple Silicon runs used AnchorMap 0.3.0 and MERIDIAN 0.7.0. Exact SciPy neighbour search replaced FAISS above ten features. The published baseline used openTSNE. Its runner preprocesses wide inputs with PCA, leaves UMAP unseeded and gives TriMap no explicit seed. Two dataset names also share the same OpenML input. [3, 5]',s=10.6,lead=14.5,limit=524)
para(48,541,'The reported medians of 0.27 s on GPU and 2.33 s on CPU match the timing file. All 20 AnchorMap timings use the faster of two warm runs. The GPU search compares all pairs up to 200,000 points, so that step has quadratic cost in this range. GPU performance, memory and full-suite CPU/GPU agreement remain unverified. [6]',s=10.6,lead=14.5,limit=601)
h(625,'Sources and reproduction files')
base='https://github.com/jacobgil/anchormap/blob/3739f4a4a420c603f40defa75b276526e3e6fa11/'
refs=[('Project page','https://jacobgil.github.io/anchormap/'),('Published aggregates',base+'docs/results.json'),('Raw scores',base+'bench/results/scores.csv'),('Group centres',base+'docs/why/pairs.json'),('CPU implementation',base+'anchormap/_cpu.py#L158-L172'),('GPU neighbour search',base+'anchormap/_gpu_setup.py#L22-L123')]
def link(x,y,label,url):
    text(x,y,label,9.8,'B',teal);width=length(label,9.8,'B')
    line(x,y+2,x+width,y+2,teal,.4)
    p.insert_link({'kind':pdf.LINK_URI,'from':pdf.Rect(x,y-11,x+width,y+4),'uri':url})
for i,(label,url) in enumerate(refs):
    link(48+(i%3)*176,647+(i//3)*19,f'[{i+1}]  {label}',url)
repo='https://github.com/kaiji123/testAnchormap'
link(48,693,'Audit repository and full methodology',repo)
link(268,693,'Per-seed scores',repo+'/blob/main/results/trials.csv')
link(399,693,'Timing protocol',base+'bench/timing.py')
note(717,'Pinned source revisions   /   AnchorMap 3739f4a   +   MERIDIAN 351828a. The repository includes all new maps, comparison scripts, checks and reproduction instructions.',limit=732)
D.set_metadata(dict(title='AnchorMap | Independent benchmark audit',author='Independent benchmark audit',subject='Quality, reproducibility and interpretation of two-dimensional embeddings'))
D.set_toc([[1,t,i+1] for i,t in enumerate(['Executive summary','Published benchmark','Evidence quality','New CPU experiments','Swiss roll experiment','Interpretation and sources'])])
out=Path('output/pdf/AnchorMap-audit.pdf');out.parent.mkdir(exist_ok=True,parents=True)
D.save(out,garbage=4,deflate=True)
