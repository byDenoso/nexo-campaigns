import pandas as pd, numpy as np, json, pickle
from sklearn.linear_model import LogisticRegression
from scipy.stats import rankdata
from feat import NOMES
F=pd.read_csv('features.csv'); A=F[F.grupo=='A']; B=F[F.grupo=='B']
med=A.f6_distnr.median(); 
for D in (A,B): D.loc[:,'f6_distnr']=D.f6_distnr.fillna(med)
mu=A[NOMES].mean(); sd=A[NOMES].std().replace(0,1)
def X(D): return ((D[NOMES]-mu)/sd).values
m=LogisticRegression(C=1.0,max_iter=1000).fit(X(A),A.pos)
def auc(y,s):
    r=rankdata(s); n1=y.sum(); n0=len(y)-n1; return (r[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
sB=m.predict_proba(X(B))[:,1]; y=B.pos.values; rb=np.random.default_rng(11)
def ic(s):
    bs=[]
    for _ in range(2000):
        i=rb.integers(0,len(B),len(B)); yy=y[i]
        if 0<yy.sum()<len(yy): bs.append(auc(yy,s[i]))
    return [round(float(np.percentile(bs,2.5)),3),round(float(np.percentile(bs,97.5)),3)]
out={"nA":len(A),"nB":len(B),"posB":int(y.sum()),"modelo":{"AUC":round(auc(y,sB),3),"IC95":ic(sB)}}
# baselines: sinal escolhido em A
for nome,col in (("pico","f1_pico"),("logn","f7_logn")):
    sg=1 if auc(A.pos.values,A[col].values)>=0.5 else -1
    s=sg*B[col].values; out["baseline_"+nome]={"sinal":sg,"AUC":round(auc(y,s),3),"IC95":ic(s)}
out["coef"]=dict(zip(NOMES,[round(float(c),3) for c in m.coef_[0]]))
out["PASSA"]=bool(out["modelo"]["AUC"]>=0.65 and out["modelo"]["IC95"][0]>0.5 and out["modelo"]["AUC"]>out["baseline_pico"]["AUC"] and out["modelo"]["AUC"]>out["baseline_logn"]["AUC"])
# por tipo (descritivo)
B=B.assign(s=sB); out["score_medio_por_tipo_B"]=B.groupby("type").s.agg(["count","mean"]).round(3).sort_values("count",ascending=False).head(10).to_dict("index")
json.dump(out,open('resultado_v04.json','w'),indent=1); pickle.dump(dict(m=m,mu=mu,sd=sd,med=med),open('modelo_v04.pkl','wb')); print(json.dumps(out,indent=1))
