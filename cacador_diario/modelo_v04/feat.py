"""Features instantâneas aos 30 d (v0.4). Reutilizável pelo Caçador: feats_from_detections(df)->dict."""
import numpy as np, pandas as pd
NOMES = ["f1_pico","f2_subida_d","f3_declinio","f4_gr","f5_tem_cor","f6_distnr","f7_logn","f8_queda"]
def feats_from_detections(d, janela=30.0, min_det=5):
    if "distnr" not in d: d["distnr"] = np.nan
    d = d[(d.isdiffpos == 1)].copy()
    d["mag"] = np.where(np.isfinite(d["magpsf_corr"]), d["magpsf_corr"], d.magpsf) if "magpsf_corr" in d else d.magpsf; d = d[np.isfinite(d.mag)].sort_values("mjd")
    if d.empty: return None
    t0 = d.mjd.iloc[0]; w = d[d.mjd <= t0 + janela]
    if len(w) < min_det: return None
    ip = w.mag.values.argmin(); tp = w.mjd.values[ip]; pk = w.mag.values[ip]
    post = w[w.mjd > tp]
    slope = np.polyfit(post.mjd - tp, post.mag, 1)[0] if len(post) >= 3 and post.mjd.nunique() >= 3 else 0.0
    near = w[(w.mjd - tp).abs() <= 5]; g = near[near.fid == 1].mag; r = near[near.fid == 2].mag
    has = len(g) > 0 and len(r) > 0
    return dict(f1_pico=pk, f2_subida_d=tp - t0, f3_declinio=slope, f4_gr=(g.median() - r.median()) if has else 0.0, f5_tem_cor=float(has),
                f6_distnr=w.distnr.where(w.distnr > -1).median(), f7_logn=np.log10(len(w)), f8_queda=w.mag.values[-1] - pk)
