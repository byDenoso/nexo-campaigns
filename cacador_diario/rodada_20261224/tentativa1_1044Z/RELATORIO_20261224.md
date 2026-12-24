# Caçador diário NEXO, 20261224 (v0.5)

> **RODADA PARCIAL: o serviço de veto falhou para mais de 10% dos objetos em ztf, arquivo_anompix.** Lote prospectivo não congelado; refazer.

> **RODADA PARCIAL: fontes fora do ar (rubin).** Lote prospectivo não congelado.

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS/SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: ztf: 120 consultados, 1 conhecidos; arquivo_anompix: 60 consultados, 4 conhecidos; arquivo_escorefraco: 60 consultados, 24 conhecidos.

## 1. ZTF26acityte (estranho; fonte ztf)
- RA/Dec 13.30869 -13.16200; tags: nan
- alertas/detecções 25; noites/dias 29
- Escore 6.35 (percentil 1.00 na sua fonte): v04_p=0.64(AUC_teste_BTS 0,78; janela 29 d)
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=13.30869&dec=-13.16200&layer=ls-dr10&zoom=15

## 2. DESI39628481708951854 (estranho; fonte arquivo_anompix)
- RA/Dec 247.49947 +30.10483; tags: GALAXY z=1.313
- alertas/detecções 1; noites/dias 1
- Escore 2.48649 (percentil 0.96 na sua fonte): pmin=0.00326
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=247.49947&dec=30.10483&layer=ls-dr10&zoom=15

## 3. GAIA5821046558716758016 (estranho; fonte arquivo_escorefraco)
- RA/Dec 245.14120 -68.53626; tags: nan
- m_AB(max)=12.85; S/N=nan; alertas/detecções 1; noites/dias 1; rms posição 0.00"
- Escore 4.04801 (percentil 1.00 na sua fonte): pmin=8.95e-06; tipo_STAR(-1)
- Filtro de conhecidos: ned_ctx:NED:WISEA J162034.03-683212.0(?)
- Viewer: https://www.legacysurvey.org/viewer?ra=245.14120&dec=-68.53626&layer=ls-dr10&zoom=15

## 4. ZTF26aconijy (bonito; fonte ztf)
- RA/Dec 20.21704 +11.45534; tags: nan
- alertas/detecções 21; noites/dias 29
- Escore 3 (percentil 0.83 na sua fonte): nao_estelar(+1); 21_deteccoes(+1); 29_d_de_historia(+1); v03_sem_curva
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=20.21704&dec=11.45534&layer=ls-dr10&zoom=15

## 5. ZTF26acjhhfy (bonito; fonte ztf)
- RA/Dec 22.71138 +6.58761; tags: stamp=SN;lc=SNIa
- alertas/detecções 44; noites/dias 25
- Escore 3.88 (percentil 0.95 na sua fonte): v04_p=0.39(AUC_teste_BTS 0,78; janela 25 d); janela_incompleta
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=22.71138&dec=6.58761&layer=ls-dr10&zoom=15

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.