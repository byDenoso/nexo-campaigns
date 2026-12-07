# Adendo A4 (22h50Z, 06/12/2026): variantes de E3, E7 e E8, fixados antes de rodar
Motivo: na E3 o CAMB usou o modelo não linear padrão do CAMB 1.6.6 (HMcode 2016, não a halofit de Takahashi) e o CLASS usou halofit; o lenteamento é sensível ao não linear. Corrigir o controle é obrigatório.
E3b: repetir E3 com CAMB halofit_version='takahashi' (prescrição casada). Mesmos critérios de E3. Reportar E3 (padrão) e E3b lado a lado.
E3c: duas cosmologias adicionais com a prescrição casada: (d) mnu=0,30 eV e Neff=3,046; (e) Neff=3,5 com mnu=0,06 (CLASS: N_ur ajustado; CAMB: nnu=3,5). Mesmos critérios.
E7: P(k) em z=0, 0,5 e 2 nas cosmologias a, b, c com prescrição casada. Critérios: linear ≤0,3% em 1e-3≤k≤0,5 h/Mpc; não linear ≤1% em 1e-3≤k≤1 h/Mpc. Reportar também o máximo em k≤5 h/Mpc sem critério.
E8 (contexto, sem critério): convergência interna do CAMB, TT/EE lenteados com AccuracyBoost=lAccuracyBoost=lSampleBoost=1 vs 2 em ΛCDM; máximo relativo ℓ 30-2500. Serve para dizer se a diferença CAMB-CLASS é maior que a convergência do próprio CAMB.
Qualquer desfecho entra no texto.
