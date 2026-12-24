# Caçador diário NEXO, 20261224 (v0.6)

> **RODADA PARCIAL: o serviço de veto falhou para mais de 10% dos objetos em arquivo_escorefraco.** Lote prospectivo não congelado; refazer.

> **RODADA PARCIAL: fontes fora do ar (rubin).** Lote prospectivo não congelado.

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS por lista pública (3"; tipo exclui, sem tipo é contexto), SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: ztf: 42 consultados, 24 conhecidos; arquivo_anompix: 60 consultados, 4 conhecidos; arquivo_escorefraco: 60 consultados, 22 conhecidos.

> **COBERTURA TRUNCADA: alerce_stamp_classifier bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. ZTF26aciwuqg (estranho; fonte ztf)
- RA/Dec 139.98833 +29.79952; tags: nan
- alertas/detecções 79; intervalo 28 d
- Escore 7 (percentil 1.00 na sua fonte): v04_p=0.70(AUC_teste_BTS 0,78; janela 28 d)
- Novidade: JÁ REPORTADO no TNS como AT2026akvs, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026akvs
- Viewer: https://www.legacysurvey.org/viewer?ra=139.98833&dec=29.79952&layer=ls-dr10&zoom=15

## 2. DESI39632936445677367 (estranho; fonte arquivo_anompix)
- RA/Dec 238.95911 +32.65790; tags: GALAXY z=0.955
- alertas/detecções 1; intervalo 1 d
- Escore 2.5225 (percentil 0.94 na sua fonte): pmin=0.003
- Novidade: sem registro no TNS (3"), nem tipo no BTS
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=238.95911&dec=32.65790&layer=ls-dr10&zoom=15

## 3. GAIA5821046558716758016 (estranho; fonte arquivo_escorefraco)
- RA/Dec 245.14120 -68.53626; tags: nan
- m_AB(max)=12.85; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 4.04801 (percentil 1.00 na sua fonte): pmin=8.95e-06; tipo_STAR(-1)
- Novidade: sem registro no TNS (3"), nem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J162034.03-683212.0(?)
- Viewer: https://www.legacysurvey.org/viewer?ra=245.14120&dec=-68.53626&layer=ls-dr10&zoom=15

## 4. GAIA4179610216810868992 (bonito; fonte arquivo_escorefraco)
- RA/Dec 292.87417 -17.89415; tags: G=15.7 plx/e=5.1
- m_AB(max)=15.72; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 2.74692 (percentil 0.75 na sua fonte): pmin=1.79e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: sem registro no TNS (3"), nem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J193129.81-175339.0(?);Gaia_fonte_sem_plx:4179610216808263040;Gaia_fonte_sem_plx:4179610216804745472
- Viewer: https://www.legacysurvey.org/viewer?ra=292.87417&dec=-17.89415&layer=ls-dr10&zoom=15

## 5. GAIA6856282145466114560 (bonito; fonte arquivo_escorefraco)
- RA/Dec 309.53564 -21.17632; tags: G=15.6 plx/e=7.2
- m_AB(max)=15.59; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 2.69134 (percentil 0.57 na sua fonte): pmin=2.04e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: sem registro no TNS (3"), nem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J203808.53-211034.5(?);Gaia_fonte_sem_plx:6856282145464964480
- Viewer: https://www.legacysurvey.org/viewer?ra=309.53564&dec=-21.17632&layer=ls-dr10&zoom=15

## Já classificados no TNS (não são achado nosso; servem para stories com o nome oficial)

- ZTF26acjulza: 2026alof(II); RA/Dec 80.64587 -11.50159
- ZTF26acityte: 2026akux(Ic-BL); RA/Dec 13.30869 -13.16200
- ZTF26acmropy: 2026amzc(Ia); RA/Dec 132.18427 +9.72078
- ZTF26acmhmjl: 2026anlq(Ia); RA/Dec 164.74108 -6.69979
- ZTF26acjnyxp: 2026amkg(Ia); RA/Dec 155.63274 +2.35412
- ZTF26aclgpwk: 2026amsv(Ia); RA/Dec 20.37039 +21.98917
- ZTF26acjnuuf: 2026almf(SN); RA/Dec 121.38368 +22.92805
- ZTF26acjhhfy: 2026aldg(Ia); RA/Dec 22.71138 +6.58761
- ZTF26acjlqfa: 2026allr(Ia); RA/Dec 30.69338 +18.15173
- ZTF26acjbtsd: 2026alfe(Ia); RA/Dec 21.39167 -8.11575
- ZTF26acjlyvn: 2026alwq(Ia); RA/Dec 27.05169 -10.57790
- ZTF26acjlnhn: 2026alfq(Iax[02cx]); RA/Dec 34.43178 +2.95710
- ZTF26acjbsok: 2026alag(Ia); RA/Dec 33.49529 -16.56900
- ZTF26acjcbyv: 2026alai(Ia); RA/Dec 29.89397 +7.27489
- ZTF26acjfrdu: 2026albz(Ia); RA/Dec 146.00800 -15.41779
- ZTF26acjzxyr: 2026amfy(Ia); RA/Dec 170.03071 -12.83126
- ZTF26acibtjn: 2026aksd(Ia); RA/Dec 144.97230 +27.49380
- ZTF26acmkruq: 2026amyk(Ia); RA/Dec 71.43351 -12.42422
- ZTF26aclsmki: 2026ampd(Ia-91T); RA/Dec 59.29216 -18.77767
- ZTF26acisjmb: 2026akvh(Ia); RA/Dec 159.58761 +3.93793
- ZTF26aciwtqg: 2026alrf(Ia); RA/Dec 162.22656 +22.26776
- ZTF26acjoebc: AT2026alzq(CV); RA/Dec 95.03302 +1.38069
- ZTF26acjlzou: AT2026alxm(CV?); RA/Dec 40.57073 -13.83345

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.