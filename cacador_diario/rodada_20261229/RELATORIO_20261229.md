# Caçador diário NEXO, 20261229 (v0.8)

> **RODADA PARCIAL: o serviço de veto falhou para mais de 10% dos objetos em rubin, ztf, arquivo_anompix, arquivo_escorefraco.** Lote prospectivo não congelado; refazer.

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS por lista pública (3"; tipo exclui, sem tipo é contexto), SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: rubin: 120 consultados, 6 conhecidos; ztf: 109 consultados, 42 conhecidos; arquivo_anompix: 60 consultados, 4 conhecidos; arquivo_escorefraco: 60 consultados, 24 conhecidos.

> **COBERTURA TRUNCADA: alerce_stamp_classifier bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. ZTF26acmhqnv (estranho; fonte ztf)
- RA/Dec 181.86482 +1.19407; tags: stamp=SN;lc=SNIbc
- alertas/detecções 20; intervalo 12 d
- Escore 6.25 (percentil 1.00 na sua fonte): v04_p=0.92(AUC_teste_BTS 0,78; janela 12 d); janela_incompleta; anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026anmt, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026anmt;nao_checado_simbad;hospedeira:NED:WISEA J120727.48+011138.0(G)
- Viewer: https://www.legacysurvey.org/viewer?ra=181.86482&dec=1.19407&layer=ls-dr10&zoom=15

## 2. GAIA5821046558716758016 (estranho; fonte arquivo_escorefraco)
- RA/Dec 245.14120 -68.53626; tags: nan
- m_AB(max)=12.85; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 1.04801 (percentil 1.00 na sua fonte): pmin=8.95e-06; tipo_STAR(-1); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad;ned_ctx:NED:WISEA J162034.03-683212.0(?)
- Viewer: https://www.legacysurvey.org/viewer?ra=245.14120&dec=-68.53626&layer=ls-dr10&zoom=15

## 3. ZTF26acjtggr (estranho; fonte ztf)
- RA/Dec 18.06181 +15.19583; tags: nan
- alertas/detecções 20; intervalo 27 d
- Escore 5.27 (percentil 0.99 na sua fonte): v04_p=0.83(AUC_teste_BTS 0,78; janela 27 d); anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026amrv, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026amrv;nao_checado_simbad
- Viewer: https://www.legacysurvey.org/viewer?ra=18.06181&dec=15.19583&layer=ls-dr10&zoom=15

## 4. ZTF26acmbhgg (bonito; fonte ztf)
- RA/Dec 62.09799 +12.58585; tags: nan
- alertas/detecções 15; intervalo 13 d
- Escore 0.86 (percentil 0.66 na sua fonte): v04_p=0.39(AUC_teste_BTS 0,78; janela 13 d); janela_incompleta; anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026anza, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026anza;nao_checado_simbad
- Viewer: https://www.legacysurvey.org/viewer?ra=62.09799&dec=12.58585&layer=ls-dr10&zoom=15

## 5. ZTF26acldufr (bonito; fonte ztf)
- RA/Dec 114.64468 +28.60980; tags: nan
- alertas/detecções 21; intervalo 17 d
- Escore 1.48 (percentil 0.73 na sua fonte): v04_p=0.45(AUC_teste_BTS 0,78; janela 17 d); janela_incompleta; anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026anad, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026anad;nao_checado_simbad
- Viewer: https://www.legacysurvey.org/viewer?ra=114.64468&dec=28.60980&layer=ls-dr10&zoom=15

## Já classificados no TNS (não são achado nosso; servem para stories com o nome oficial)

- LSST171387479507075098: AT 2026aqei; RA/Dec 9.15516 -44.21131
- ZTF26acmaylj: 2026anoj(Ia); RA/Dec 53.14389 +15.15133
- ZTF26acmkruq: 2026amyk(Ia); RA/Dec 71.43351 -12.42422
- ZTF26aclxfjh: 2026annb(Ia); RA/Dec 29.30256 +1.15083
- ZTF26acmropy: 2026amzc(Ia); RA/Dec 132.18426 +9.72077
- ZTF20aanmyou: 2026amsq(Ia); RA/Dec 119.02961 +22.79104
- ZTF26acmmesr: 2026anol(Ia); RA/Dec 116.72753 +8.31688
- ZTF26acmuppt: 2026ansn(Ia); RA/Dec 59.68233 +15.22539
- ZTF26acjpnyg: 2026anil(SN); RA/Dec 182.19547 +19.72132
- ZTF26acjpvup: 2026alww(Ia); RA/Dec 117.58135 +13.53270
- ZTF26ackmnee: 2026amvm(Ia); RA/Dec 173.35900 +7.48177
- ZTF26aclgpwk: 2026amsv(Ia); RA/Dec 20.37039 +21.98917
- ZTF26ackmrbo: 2026amxh(Ia); RA/Dec 208.33975 +6.01064
- ZTF26acjnuuf: 2026almf(SN); RA/Dec 121.38368 +22.92805
- ZTF26acklxcy: 2026amku(II); RA/Dec 119.48601 +30.02742
- ZTF26acjlnhn: 2026alfq(Iax[02cx]); RA/Dec 34.43178 +2.95710
- ZTF26acjlyvn: 2026alwq(Ia); RA/Dec 27.05169 -10.57790
- ZTF26acjgwbo: 2026alfp(Ia); RA/Dec 7.83145 +5.15934
- ZTF26ackxajp: 2026amvl(Ia); RA/Dec 129.19729 +3.89265
- ZTF26ackghwc: 2026amkm(Ia); RA/Dec 77.92441 -7.06403
- ZTF26ackmrgn: 2026amwn(Ia); RA/Dec 204.23112 +2.48651
- ZTF26acjfrdu: 2026albz(Ia); RA/Dec 146.00800 -15.41779
- ZTF26acjnxjo: 2026alst(Ia); RA/Dec 99.53870 +27.85253
- ZTF26acjlqfa: 2026allr(Ia); RA/Dec 30.69338 +18.15173
- ZTF26ackehqe: 2026almo(Ia); RA/Dec 55.51198 -17.51257
- ZTF26acjkpys: 2026alet(IIb); RA/Dec 48.76574 -2.53100
- ZTF26acmksep: 2026anoo(Ia); RA/Dec 74.48015 +0.10919
- ZTF26acjoayo: 2026alwt(Ia); RA/Dec 180.03705 +16.47169
- ZTF26acmanpa: AT2026anqh(TDE?); RA/Dec 12.24473 +12.28443
- ZTF26acjulza: 2026alof(II); RA/Dec 80.64586 -11.50159
- ZTF26acjmcyp: 2026alfx(Ia); RA/Dec 54.01864 -5.46442
- ZTF26acjlzou: AT2026alxm(CV?); RA/Dec 40.57073 -13.83345
- ZTF26ackqpqh: AT2026amtd(CV); RA/Dec 101.08033 +28.84498
- ZTF26acjoebc: AT2026alzq(CV); RA/Dec 95.03302 +1.38069

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.