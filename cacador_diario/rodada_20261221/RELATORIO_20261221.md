# Caçador diário NEXO, 20261221 (v0.4)

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS/SSO via Fink, registro_conhecidos.

Fontes e filtro: rubin: 120 consultados, 33 conhecidos; ztf: 120 consultados, 76 conhecidos; arquivo_anompix: 60 consultados, 32 conhecidos; arquivo_escorefraco: 60 consultados, 60 conhecidos.

## 1. LSST171369944459509805 (estranho; fonte rubin)
- RA/Dec 150.46767 +3.74971; tags: extragalactic_new_candidate
- m_AB(max)=22.42; S/N=12; alertas/detecções 6; noites/dias 2; rms posição 0.09"
- Escore 3 (percentil 0.97 na sua fonte): 6_alertas(+1); 2_noites(+2)
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=150.46767&dec=3.74971&layer=ls-dr10&zoom=15

## 2. ZTF26acicvir (estranho; fonte ztf)
- RA/Dec 345.31867 -8.28354; tags: nan
- alertas/detecções 21; noites/dias 29
- Escore 8.59 (percentil 1.00 na sua fonte): v04_p=0.86(AUC_teste_BTS 0,78; janela 29 d)
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=345.31867&dec=-8.28354&layer=ls-dr10&zoom=15

## 3. DESI39632936445677367 (estranho; fonte arquivo_anompix)
- RA/Dec 238.95911 +32.65790; tags: GALAXY z=0.955
- alertas/detecções 1; noites/dias 1
- Escore 2.5225 (percentil 0.96 na sua fonte): pmin=0.003
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=238.95911&dec=32.65790&layer=ls-dr10&zoom=15

## 4. ZTF26acivmqv (bonito; fonte ztf)
- RA/Dec 77.73674 -13.28570; tags: nan
- alertas/detecções 21; noites/dias 29
- Escore 3.66 (percentil 0.30 na sua fonte): v04_p=0.37(AUC_teste_BTS 0,78; janela 29 d)
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=77.73674&dec=-13.28570&layer=ls-dr10&zoom=15

## 5. ZTF26acizuby (bonito; fonte ztf)
- RA/Dec 75.89067 -2.96887; tags: nan
- alertas/detecções 20; noites/dias 22
- Escore 3.41 (percentil 0.18 na sua fonte): v04_p=0.34(AUC_teste_BTS 0,78; janela 22 d); janela_incompleta
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=75.89067&dec=-2.96887&layer=ls-dr10&zoom=15

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.