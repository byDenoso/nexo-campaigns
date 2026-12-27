# Caçador diário NEXO, 20261227 (v0.8)

> **RODADA PARCIAL: o serviço de veto falhou para mais de 10% dos objetos em rubin, ztf, arquivo_anompix, arquivo_escorefraco.** Lote prospectivo não congelado; refazer.

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS por lista pública (3"; tipo exclui, sem tipo é contexto), SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: rubin: 120 consultados, 7 conhecidos; ztf: 120 consultados, 32 conhecidos; arquivo_anompix: 60 consultados, 4 conhecidos; arquivo_escorefraco: 60 consultados, 24 conhecidos.

> **COBERTURA TRUNCADA: fink_extragalactic_new_candidate bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. LSST171374298762575995 (estranho; fonte rubin)
- RA/Dec 71.20575 -59.40440; tags: hostless_candidate
- m_AB(max)=21.43; S/N=26; alertas/detecções 1; intervalo 6 d; rms posição 0.00"
- Escore 1 (percentil 1.00 na sua fonte): sem_hospedeira(+2); 2_ou_mais_noites(intervalo 6 d,+2); anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026aqir, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026aqir;nao_checado_simbad
- Viewer: https://www.legacysurvey.org/viewer?ra=71.20575&dec=-59.40440&layer=ls-dr10&zoom=15

## 2. ZTF26acjtggr (estranho; fonte ztf)
- RA/Dec 18.06181 +15.19583; tags: nan
- alertas/detecções 20; intervalo 27 d
- Escore 5.27 (percentil 1.00 na sua fonte): v04_p=0.83(AUC_teste_BTS 0,78; janela 27 d); anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026amrv, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026amrv;nao_checado_simbad
- Viewer: https://www.legacysurvey.org/viewer?ra=18.06181&dec=15.19583&layer=ls-dr10&zoom=15

## 3. GAIA5821046558716758016 (estranho; fonte arquivo_escorefraco)
- RA/Dec 245.14120 -68.53626; tags: nan
- m_AB(max)=12.85; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 1.04801 (percentil 1.00 na sua fonte): pmin=8.95e-06; tipo_STAR(-1); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad;ned_ctx:NED:WISEA J162034.03-683212.0(?)
- Viewer: https://www.legacysurvey.org/viewer?ra=245.14120&dec=-68.53626&layer=ls-dr10&zoom=15

## 4. ZTF23abqtaqd (bonito; fonte ztf)
- RA/Dec 65.31844 +9.61148; tags: nan
- alertas/detecções 8; intervalo 21 d
- Escore 3.87 (percentil 0.98 na sua fonte): v04_p=0.79(AUC_teste_BTS 0,78; janela 21 d); janela_incompleta; fonte_Gaia(-1); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad;ned_ctx:NED:WISEA J042116.41+093641.0(?);Gaia_fonte_sem_plx:3299814203763242496
- Viewer: https://www.legacysurvey.org/viewer?ra=65.31844&dec=9.61148&layer=ls-dr10&zoom=15

## 5. ZTF26acmpxrb (bonito; fonte ztf)
- RA/Dec 129.32464 -3.08786; tags: nan
- alertas/detecções 16; intervalo 8 d
- Escore 1.14 (percentil 0.60 na sua fonte): v04_p=0.41(AUC_teste_BTS 0,78; janela 8 d); janela_incompleta; anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026anxe, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026anxe;nao_checado_simbad
- Viewer: https://www.legacysurvey.org/viewer?ra=129.32464&dec=-3.08786&layer=ls-dr10&zoom=15

## Já classificados no TNS (não são achado nosso; servem para stories com o nome oficial)

- LSST171391875795648570: SN 2026ahmy; RA/Dec 50.24520 -45.25320
- ZTF26acjqasn: 2026anlv(II); RA/Dec 189.89303 -16.29042
- ZTF26aclxfjh: 2026annb(Ia); RA/Dec 29.30254 +1.15083
- ZTF26acjnmkt: 2026alri(Ia); RA/Dec 80.48816 -5.64498
- ZTF26acjpnyg: 2026anil(SN); RA/Dec 182.19547 +19.72132
- ZTF26ackmrfc: 2026amwy(Ia); RA/Dec 212.16611 +10.84074
- ZTF26ackmnee: 2026amvm(Ia); RA/Dec 173.35900 +7.48177
- ZTF26ackghwc: 2026amkm(Ia); RA/Dec 77.92441 -7.06403
- ZTF26ackmrbo: 2026amxh(Ia); RA/Dec 208.33976 +6.01064
- ZTF26aclgpwk: 2026amsv(Ia); RA/Dec 20.37039 +21.98917
- ZTF26acjlyvn: 2026alwq(Ia); RA/Dec 27.05169 -10.57790
- ZTF26acjobys: 2026amak(Ia); RA/Dec 157.55950 +22.63862
- ZTF26acjcbyv: 2026alai(Ia); RA/Dec 29.89397 +7.27489
- ZTF26acjlnhn: 2026alfq(Iax[02cx]); RA/Dec 34.43178 +2.95710
- ZTF26ackxajp: 2026amvl(Ia); RA/Dec 129.19729 +3.89265
- ZTF26acjbtsd: 2026alfe(Ia); RA/Dec 21.39167 -8.11574
- ZTF26acjfrdu: 2026albz(Ia); RA/Dec 146.00800 -15.41779
- ZTF26acjulza: 2026alof(II); RA/Dec 80.64587 -11.50159
- ZTF26acjhhfy: 2026aldg(Ia); RA/Dec 22.71138 +6.58761
- ZTF26acjnxjo: 2026alst(Ia); RA/Dec 99.53870 +27.85253
- ZTF26ackmrgn: 2026amwn(Ia); RA/Dec 204.23112 +2.48649
- ZTF26acmhmjl: 2026anlq(Ia); RA/Dec 164.74109 -6.69977
- ZTF26acjlqfa: 2026allr(Ia); RA/Dec 30.69338 +18.15173
- ZTF26acjkpys: 2026alet(IIb); RA/Dec 48.76574 -2.53100
- ZTF26acmksep: 2026anoo(Ia); RA/Dec 74.48015 +0.10919
- ZTF26acjbsok: 2026alag(Ia); RA/Dec 33.49529 -16.56900
- ZTF26ackehqe: 2026almo(Ia); RA/Dec 55.51198 -17.51258
- ZTF26acjgwbo: 2026alfp(Ia); RA/Dec 7.83145 +5.15934
- ZTF26acmaylj: 2026anoj(Ia); RA/Dec 53.14388 +15.15133
- ZTF26acmanpa: AT2026anqh(TDE?); RA/Dec 12.24477 +12.28443
- ZTF26acmkejn: 2026anoh(Ib/c); RA/Dec 76.07509 +3.54374
- ZTF26acjoayo: 2026alwt(Ia); RA/Dec 180.03705 +16.47169
- ZTF26acixxii: 2026akxf(II); RA/Dec 229.54853 +14.59848

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.