import sys; sys.path.insert(0,'/home/user/cacador')
import cacador as c, pandas as pd, numpy as np, requests, json
from concurrent.futures import ThreadPoolExecutor
b=pd.read_csv('/tmp/bts.csv'); rng=np.random.default_rng(7)
P=b[b.type.str.contains('SLSN|TDE|IIn|Ibn|Icn|CSM|FBOT',na=False)]
N=b[b.type.isin(['SN Ia','SN Ia-91T','SN II','SN IIP','SN IIb','SN Ib','SN Ic'])]
P=P.sample(min(150,len(P)),random_state=7); N=N.sample(450,random_state=7)
L=pd.concat([P.assign(pos=1),N.assign(pos=0)])[['ZTFID','type','pos']]
def get(oid):
    for _ in range(3):
        try:
            o=requests.get(f"https://api.alerce.online/ztf/v1/objects/{oid}",timeout=60).json()
            p=requests.get(f"https://api.alerce.online/ztf/v1/objects/{oid}/probabilities",timeout=60).json()
            return oid,o,p
        except Exception: pass
    return oid,None,None
with ThreadPoolExecutor(6) as ex: R=list(ex.map(get,L.ZTFID))
rows=[]
for oid,o,p in R:
    if not o or not p: continue
    d=pd.DataFrame(p)
    def top(name):
        x=d[d.classifier_name==name]
        if x.empty: return (None,np.nan)
        # ultima versao do classificador, ranking 1 (maior prob)
        x=x[x.ranking==1]; r=x.iloc[-1]; return r.class_name,r.probability
    sc,sp=top("stamp_classifier"); lc,lp=top("lc_classifier")
    rows.append(dict(oid=oid,stamp_class=sc,stamp_p=sp,lc_class=lc,lc_p=lp,ndet=o["ndet"],first=o["firstmjd"],last=o["lastmjd"],stellar=o["stellar"]))
F=pd.DataFrame(rows).merge(L,left_on="oid",right_on="ZTFID"); F=F.dropna(subset=["stamp_class","lc_class"])
def S(r,drop_hist=False,drop_rara=False):
    s,w=c.escore_ztf_linha(r)
    if drop_hist:
        s-=sum(1 for x in w if "_deteccoes" in x or "_d_de_historia" in x)
    if drop_rara: s-=sum(2 for x in w if "classe_rara_lc" in x)
    return s
F["S1"]=[S(r,True) for _,r in F.iterrows()]; F["S2"]=[S(r) for _,r in F.iterrows()]; F["S3"]=[S(r,True,True) for _,r in F.iterrows()]
def auc(y,s):
    from scipy.stats import rankdata
    r=rankdata(s); n1=y.sum(); n0=len(y)-n1; return (r[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
out={"n":len(F),"n_pos":int(F.pos.sum())}
rb=np.random.default_rng(7)
for k in ("S1","S2","S3"):
    a=auc(F.pos.values,F[k].values); bs=[]
    for _ in range(2000):
        i=rb.integers(0,len(F),len(F)); y=F.pos.values[i]
        if 0<y.sum()<len(y): bs.append(auc(y,F[k].values[i]))
    out[k]={"AUC":round(a,3),"IC95":[round(float(np.percentile(bs,2.5)),3),round(float(np.percentile(bs,97.5)),3)]}
out["PASSA_primario"]=bool(out["S1"]["AUC"]>=0.60 and out["S1"]["IC95"][0]>0.50)
out["recall_por_tipo_S1_ge_mediana_pos"]=None
F.to_csv("bts_retro_scores.csv",index=False); json.dump(out,open("resultado.json","w"),indent=1); print(json.dumps(out,indent=1))
print(F.groupby("type").S1.agg(["count","mean"]).round(2).sort_values("count",ascending=False).head(15))
