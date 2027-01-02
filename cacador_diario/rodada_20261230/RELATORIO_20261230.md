# Caçador diário NEXO, 20261230 (v0.8)

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS por lista pública (3"; tipo exclui, sem tipo é contexto), SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: rubin: 85 consultados, 6 conhecidos; ztf: 83 consultados, 46 conhecidos; arquivo_anompix: 60 consultados, 5 conhecidos; arquivo_escorefraco: 60 consultados, 36 conhecidos.

> **COBERTURA TRUNCADA: alerce_stamp_classifier bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. LSST171400679922335804 (estranho; fonte rubin)
- RA/Dec 5.13469 -88.06134; tags: extragalactic_new_candidate
- m_AB(max)=21.84; S/N=32; alertas/detecções 1; intervalo 2 d; rms posição 0.00"
- Escore 3 (percentil 1.00 na sua fonte): snr>30(+1); 2_ou_mais_noites(intervalo 2 d,+2)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J002032.35-880340.1(?)
- Viewer: https://www.legacysurvey.org/viewer?ra=5.13469&dec=-88.06134&layer=ls-dr10&zoom=15

## 2. ZTF26acmhqnv (estranho; fonte ztf)
- RA/Dec 181.86482 +1.19407; tags: stamp=SN;lc=SNIbc
- alertas/detecções 20; intervalo 12 d
- Escore 9.25 (percentil 1.00 na sua fonte): v04_p=0.92(AUC_teste_BTS 0,78; janela 12 d); janela_incompleta
- Novidade: JÁ REPORTADO no TNS como AT2026anmt, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026anmt;hospedeira:SDSS J120727.48+011138.5(G);hospedeira:NED:WISEA J120727.48+011138.0(G)
- Viewer: https://www.legacysurvey.org/viewer?ra=181.86482&dec=1.19407&layer=ls-dr10&zoom=15

## 3. DESI39632936445677367 (estranho; fonte arquivo_anompix)
- RA/Dec 238.95911 +32.65790; tags: GALAXY z=0.955
- alertas/detecções 1; intervalo 1 d
- Escore 2.5225 (percentil 0.94 na sua fonte): pmin=0.003
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=238.95911&dec=32.65790&layer=ls-dr10&zoom=15

## 4. GAIA4179610216810868992 (bonito; fonte arquivo_escorefraco)
- RA/Dec 292.87417 -17.89415; tags: G=15.7 plx/e=5.1
- m_AB(max)=15.72; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 2.74692 (percentil 0.44 na sua fonte): pmin=1.79e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J193129.81-175339.0(?);Gaia_fonte_sem_plx:4179610216808263040;Gaia_fonte_sem_plx:4179610216804745472
- Viewer: https://www.legacysurvey.org/viewer?ra=292.87417&dec=-17.89415&layer=ls-dr10&zoom=15

## 5. GAIA6857897186307510656 (bonito; fonte arquivo_escorefraco)
- RA/Dec 311.02659 -20.26636; tags: G=15.7 plx/e=5.6
- m_AB(max)=15.69; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 2.74692 (percentil 0.44 na sua fonte): pmin=1.79e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J204406.38-201559.0(?);Gaia_fonte_sem_plx:6857897190604629376
- Viewer: https://www.legacysurvey.org/viewer?ra=311.02659&dec=-20.26636&layer=ls-dr10&zoom=15

## Já classificados no TNS (não são achado nosso; servem para stories com o nome oficial)

- LSST171339189293416518: AT 2026anoc; RA/Dec 51.95693 -28.81033
- LSST171387479507075098: AT 2026aqei; RA/Dec 9.15516 -44.21131
- ZTF26acmaylj: 2026anoj(Ia); RA/Dec 53.14389 +15.15133
- ZTF26acjrnwq: 2026amgl(Ia); RA/Dec 30.47244 +12.04729
- ZTF26acmkruq: 2026amyk(Ia); RA/Dec 71.43351 -12.42422
- ZTF26aclxfjh: 2026annb(Ia); RA/Dec 29.30256 +1.15083
- ZTF26aclxjsi: 2026angx(Ia); RA/Dec 5.22069 +20.27249
- ZTF26acjyftn: 2026amro(Ia); RA/Dec 146.17621 -6.13222
- ZTF26acmropy: 2026amzc(Ia); RA/Dec 132.18426 +9.72077
- ZTF26acngytx: 2026anzj(Ia); RA/Dec 106.49344 +29.51762
- ZTF26aclfxct: 2026angn(Ia); RA/Dec 34.96621 +25.37681
- ZTF20aanmyou: 2026amsq(Ia); RA/Dec 119.02961 +22.79104
- ZTF26acmmesr: 2026anol(Ia); RA/Dec 116.72753 +8.31688
- ZTF26acmuppt: 2026ansn(Ia); RA/Dec 59.68233 +15.22539
- ZTF26acmgxgu: 2026anit(Ia); RA/Dec 195.01229 +22.04958
- ZTF26acmhmjl: 2026anlq(Ia); RA/Dec 164.74107 -6.69977
- ZTF26ackmnee: 2026amvm(Ia); RA/Dec 173.35900 +7.48177
- ZTF26aclgpwk: 2026amsv(Ia); RA/Dec 20.37039 +21.98917
- ZTF26acjqdsl: 2026amdl(Ia); RA/Dec 122.92876 +23.08890
- ZTF26ackmrbo: 2026amxh(Ia); RA/Dec 208.33975 +6.01064
- ZTF26acjnuuf: 2026almf(SN); RA/Dec 121.38368 +22.92805
- ZTF26ackmrfc: 2026amwy(Ia); RA/Dec 212.16611 +10.84074
- ZTF26acklxcy: 2026amku(II); RA/Dec 119.48601 +30.02742
- ZTF26acjlyvn: 2026alwq(Ia); RA/Dec 27.05169 -10.57790
- ZTF26ackxajp: 2026amvl(Ia); RA/Dec 129.19729 +3.89265
- ZTF26acmgwla: 2026anxb(Ia); RA/Dec 176.25129 +4.83098
- ZTF26ackmrgn: 2026amwn(Ia); RA/Dec 204.23112 +2.48651
- ZTF26acjnxjo: 2026alst(Ia); RA/Dec 99.53870 +27.85253
- ZTF26aclhngr: 2026anfi(Ia); RA/Dec 46.26193 -8.73382
- ZTF26ackehqe: 2026almo(Ia); RA/Dec 55.51198 -17.51257
- ZTF26acmksep: 2026anoo(Ia); RA/Dec 74.48015 +0.10919
- ZTF26acjoayo: 2026alwt(Ia); RA/Dec 180.03705 +16.47169
- ZTF26acmanpa: AT2026anqh(TDE?); RA/Dec 12.24473 +12.28443
- ZTF26acjulza: 2026alof(II); RA/Dec 80.64586 -11.50159
- ZTF26acjlzou: AT2026alxm(CV?); RA/Dec 40.57073 -13.83345

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.