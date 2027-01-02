# Caçador diário NEXO, 20261220 (v0.4)

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS/SSO via Fink, registro_conhecidos.

Fontes e filtro: rubin: 120 consultados, 34 conhecidos; ztf: 120 consultados, 74 conhecidos; arquivo_anompix: 60 consultados, 32 conhecidos; arquivo_escorefraco: 60 consultados, 60 conhecidos.

## 1. LSST171361154946302036 (estranho; fonte rubin)
- RA/Dec 148.68436 +1.41304; tags: faint_trails
- m_AB(max)=19.44; S/N=32; alertas/detecções 1; noites/dias 1; rms posição 0.00"
- Escore 2 (percentil 0.99 na sua fonte): brilhante(m=19.4,+1); rastro_fraco(+1); snr>30(+1); uma_noite_so(-1)
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=148.68436&dec=1.41304&layer=ls-dr10&zoom=15

## 2. ZTF26aciwuqg (estranho; fonte ztf)
- RA/Dec 139.98833 +29.79951; tags: nan
- alertas/detecções 72; noites/dias 24
- Escore 7.12 (percentil 1.00 na sua fonte): v04_p=0.71(AUC_teste_BTS 0,78; janela 24 d); janela_incompleta
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=139.98833&dec=29.79951&layer=ls-dr10&zoom=15

## 3. DESI39632966321702218 (estranho; fonte arquivo_anompix)
- RA/Dec 210.54647 +34.35477; tags: GALAXY z=1.204
- alertas/detecções 1; noites/dias 1
- Escore 2.48649 (percentil 0.96 na sua fonte): pmin=0.00326
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=210.54647&dec=34.35477&layer=ls-dr10&zoom=15

## 4. ZTF26acjnsqy (bonito; fonte ztf)
- RA/Dec 129.43163 +6.29567; tags: nan
- alertas/detecções 19; noites/dias 12
- Escore 3.72 (percentil 0.74 na sua fonte): v04_p=0.37(AUC_teste_BTS 0,78; janela 12 d); janela_incompleta
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=129.43163&dec=6.29567&layer=ls-dr10&zoom=15

## 5. ZTF26acizuby (bonito; fonte ztf)
- RA/Dec 75.89067 -2.96887; tags: nan
- alertas/detecções 20; noites/dias 22
- Escore 3.41 (percentil 0.67 na sua fonte): v04_p=0.34(AUC_teste_BTS 0,78; janela 22 d); janela_incompleta
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=75.89067&dec=-2.96887&layer=ls-dr10&zoom=15

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.