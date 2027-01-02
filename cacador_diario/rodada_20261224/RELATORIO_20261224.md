# Caçador diário NEXO, 20261224 (v0.6)

> **RODADA PARCIAL: o serviço de veto falhou para mais de 10% dos objetos em ztf, arquivo_escorefraco.** Lote prospectivo não congelado; refazer.

> **RODADA PARCIAL: fontes fora do ar (rubin).** Lote prospectivo não congelado.

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS por lista pública (3"; tipo exclui, sem tipo é contexto), SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: ztf: 71 consultados, 38 conhecidos; arquivo_anompix: 60 consultados, 4 conhecidos; arquivo_escorefraco: 60 consultados, 24 conhecidos.

> **COBERTURA TRUNCADA: alerce_stamp_classifier bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. ZTF26acmirpu (estranho; fonte ztf)
- RA/Dec 23.61409 +20.11195; tags: nan
- alertas/detecções 10; intervalo 10 d
- Escore 4.71 (percentil 1.00 na sua fonte): v04_p=0.47(AUC_teste_BTS 0,78; janela 10 d); janela_incompleta
- Novidade: JÁ REPORTADO no TNS como AT2026anns, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026anns;ned_ctx:NED:GALEXASC J013427.26+200643.4(?)
- Viewer: https://www.legacysurvey.org/viewer?ra=23.61409&dec=20.11195&layer=ls-dr10&zoom=15

## 2. DESI39632936445677367 (estranho; fonte arquivo_anompix)
- RA/Dec 238.95911 +32.65790; tags: GALAXY z=0.955
- alertas/detecções 1; intervalo 1 d
- Escore 2.5225 (percentil 0.94 na sua fonte): pmin=0.003
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=238.95911&dec=32.65790&layer=ls-dr10&zoom=15

## 3. GAIA1664907964505067520 (estranho; fonte arquivo_escorefraco)
- RA/Dec 208.31596 +63.76269; tags: G=14.9 plx/e=-4.8
- m_AB(max)=14.94; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 2.98996 (percentil 1.00 na sua fonte): pmin=1.02e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: hospedeira:NED:PG 1351+640(G);Gaia_fonte_sem_plx:1664907964505067520
- Viewer: https://www.legacysurvey.org/viewer?ra=208.31596&dec=63.76269&layer=ls-dr10&zoom=15

## 4. GAIA4179610216810868992 (bonito; fonte arquivo_escorefraco)
- RA/Dec 292.87417 -17.89415; tags: G=15.7 plx/e=5.1
- m_AB(max)=15.72; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 2.74692 (percentil 0.60 na sua fonte): pmin=1.79e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J193129.81-175339.0(?);Gaia_fonte_sem_plx:4179610216808263040;Gaia_fonte_sem_plx:4179610216804745472
- Viewer: https://www.legacysurvey.org/viewer?ra=292.87417&dec=-17.89415&layer=ls-dr10&zoom=15

## 5. GAIA6862099524044140416 (bonito; fonte arquivo_escorefraco)
- RA/Dec 309.97950 -17.27886; tags: G=15.5 plx/e=18.0
- m_AB(max)=15.54; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 2.69134 (percentil 0.35 na sua fonte): pmin=2.04e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J203955.07-171643.8(?);Gaia_fonte_sem_plx:6862099524045822464
- Viewer: https://www.legacysurvey.org/viewer?ra=309.97950&dec=-17.27886&layer=ls-dr10&zoom=15

## Já classificados no TNS (não são achado nosso; servem para stories com o nome oficial)

- ZTF26acjulza: 2026alof(II); RA/Dec 80.64587 -11.50159
- ZTF26acityte: 2026akux(Ic-BL); RA/Dec 13.30869 -13.16200
- ZTF26aciskvc: 2026ajyd(II); RA/Dec 153.31988 -2.53246
- ZTF26acmropy: 2026amzc(Ia); RA/Dec 132.18427 +9.72078
- ZTF26acjqasn: 2026anlv(II); RA/Dec 189.89303 -16.29042
- ZTF26ackmrbo: 2026amxh(Ia); RA/Dec 208.33976 +6.01063
- ZTF26acjnyxp: 2026amkg(Ia); RA/Dec 155.63274 +2.35412
- ZTF26aclgpwk: 2026amsv(Ia); RA/Dec 20.37039 +21.98917
- ZTF26aciskab: 2026aktt(II); RA/Dec 145.32482 -20.49226
- ZTF26ackmnee: 2026amvm(Ia); RA/Dec 173.35900 +7.48177
- ZTF26aclflta: 2026amxl(Ia); RA/Dec 214.78828 +10.41176
- ZTF26acjhhfy: 2026aldg(Ia); RA/Dec 22.71138 +6.58761
- ZTF26acjlqfa: 2026allr(Ia); RA/Dec 30.69338 +18.15173
- ZTF26acjbtsd: 2026alfe(Ia); RA/Dec 21.39167 -8.11575
- ZTF26acjlyvn: 2026alwq(Ia); RA/Dec 27.05169 -10.57790
- ZTF26acjlnhn: 2026alfq(Iax[02cx]); RA/Dec 34.43178 +2.95710
- ZTF26acmhmjl: 2026anlq(Ia); RA/Dec 164.74108 -6.69979
- ZTF26ackmrfc: 2026amwy(Ia); RA/Dec 212.16612 +10.84074
- ZTF26acjnuuf: 2026almf(SN); RA/Dec 121.38368 +22.92804
- ZTF26acjbsok: 2026alag(Ia); RA/Dec 33.49529 -16.56900
- ZTF26acjobys: 2026amak(Ia); RA/Dec 157.55950 +22.63862
- ZTF26acjqhem: 2026alvk(Ia); RA/Dec 151.97952 +9.42995
- ZTF26ackxajp: 2026amvl(Ia); RA/Dec 129.19729 +3.89265
- ZTF26acjcbyv: 2026alai(Ia); RA/Dec 29.89397 +7.27489
- ZTF26acjfrdu: 2026albz(Ia); RA/Dec 146.00800 -15.41779
- ZTF26acjzxyr: 2026amfy(Ia); RA/Dec 170.03071 -12.83126
- ZTF26acibtjn: 2026aksd(Ia); RA/Dec 144.97230 +27.49380
- ZTF26acjfugi: 2026alca(Ia); RA/Dec 163.92411 +3.43000
- ZTF26acjoayo: 2026alwt(Ia); RA/Dec 180.03705 +16.47169
- ZTF26acisgge: 2026aktn(Ia); RA/Dec 165.87882 +22.43356
- ZTF26acmkruq: 2026amyk(Ia); RA/Dec 71.43351 -12.42422
- ZTF26acisjmb: 2026akvh(Ia); RA/Dec 159.58761 +3.93793
- ZTF26aciwtqg: 2026alrf(Ia); RA/Dec 162.22656 +22.26776
- ZTF26acisktj: 2026ajoi(Ia); RA/Dec 151.51660 +2.43585
- ZTF26aciskwm: 2026akhl(Ia); RA/Dec 141.27881 -20.21241
- ZTF26acjoebc: AT2026alzq(CV); RA/Dec 95.03302 +1.38069
- ZTF26acjlzou: AT2026alxm(CV?); RA/Dec 40.57073 -13.83345

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.