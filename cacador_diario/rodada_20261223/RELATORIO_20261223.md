# Caçador diário NEXO, 20261223 (v0.5)

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS/SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: rubin: 120 consultados, 1 conhecidos; ztf: 120 consultados, 12 conhecidos; arquivo_anompix: 60 consultados, 4 conhecidos; arquivo_escorefraco: 60 consultados, 24 conhecidos.

> **COBERTURA TRUNCADA: fink_extragalactic_new_candidate, alerce_stamp_classifier bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. LSST313972184732663871 (estranho; fonte rubin)
- RA/Dec 150.06800 +1.18018; tags: faint_trails
- m_AB(max)=19.83; S/N=68; alertas/detecções 1; noites/dias 346; rms posição 0.00"
- Escore 4 (percentil 1.00 na sua fonte): rastro_fraco(+1); snr>30(+1); 346_noites(+2)
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=150.06800&dec=1.18018&layer=ls-dr10&zoom=15

## 2. ZTF26aciwuqg (estranho; fonte ztf)
- RA/Dec 139.98833 +29.79951; tags: nan
- alertas/detecções 76; noites/dias 24
- Escore 7.3 (percentil 1.00 na sua fonte): v04_p=0.73(AUC_teste_BTS 0,78; janela 24 d); janela_incompleta
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=139.98833&dec=29.79951&layer=ls-dr10&zoom=15

## 3. DESI39632936445677367 (estranho; fonte arquivo_anompix)
- RA/Dec 238.95911 +32.65790; tags: GALAXY z=0.955
- alertas/detecções 1; noites/dias 1
- Escore 2.5225 (percentil 0.94 na sua fonte): pmin=0.003
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=238.95911&dec=32.65790&layer=ls-dr10&zoom=15

## 4. ZTF26acldufr (bonito; fonte ztf)
- RA/Dec 114.64468 +28.60980; tags: nan
- alertas/detecções 19; noites/dias 10
- Escore 5.46 (percentil 0.81 na sua fonte): v04_p=0.55(AUC_teste_BTS 0,78; janela 10 d); janela_incompleta
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=114.64468&dec=28.60980&layer=ls-dr10&zoom=15

## 5. ZTF26acohmqu (bonito; fonte ztf)
- RA/Dec 148.59875 +8.00132; tags: nan
- alertas/detecções 10; noites/dias 15
- Escore 5.43 (percentil 0.80 na sua fonte): v04_p=0.54(AUC_teste_BTS 0,78; janela 15 d); janela_incompleta
- Filtro de conhecidos: ned_ctx:NED:SDSS J095423.69+080004.6(*);ned_ctx:NED:WISEA J095423.52+080003.6(?)
- Viewer: https://www.legacysurvey.org/viewer?ra=148.59875&dec=8.00132&layer=ls-dr10&zoom=15

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.