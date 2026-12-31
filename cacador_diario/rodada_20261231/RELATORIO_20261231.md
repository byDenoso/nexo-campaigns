# Caçador diário NEXO, 20261231 (v0.8)

> **RODADA PARCIAL: o serviço de veto falhou para mais de 10% dos objetos em rubin, ztf, arquivo_anompix, arquivo_escorefraco.** Lote prospectivo não congelado; refazer.

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS por lista pública (3"; tipo exclui, sem tipo é contexto), SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: rubin: 120 consultados, 3 conhecidos; ztf: 35 consultados, 12 conhecidos; arquivo_anompix: 60 consultados, 4 conhecidos; arquivo_escorefraco: 60 consultados, 24 conhecidos.

> **COBERTURA TRUNCADA: fink_extragalactic_new_candidate bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. LSST171413896918728712 (estranho; fonte rubin)
- RA/Dec 151.48682 +2.48928; tags: extragalactic_new_candidate
- m_AB(max)=19.99; S/N=134; alertas/detecções 3; intervalo 2 d; rms posição 0.01"
- Escore 1 (percentil 0.99 na sua fonte): 3_alertas(+1); snr>30(+1); 2_ou_mais_noites(intervalo 2 d,+2); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad;hospedeira:NED:WISEA J100556.89+022920.9(G)
- Viewer: https://www.legacysurvey.org/viewer?ra=151.48682&dec=2.48928&layer=ls-dr10&zoom=15

## 2. ZTF26acmgykq (estranho; fonte ztf)
- RA/Dec 190.64423 +14.71295; tags: stamp=SN;lc=SLSN
- alertas/detecções 17; intervalo 18 d
- Escore 3.84 (percentil 1.00 na sua fonte): v04_p=0.68(AUC_teste_BTS 0,78; janela 18 d); janela_incompleta; anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026anwl, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026anwl;nao_checado_simbad;hospedeira:NED:WISEA J124234.71+144247.2(G)
- Viewer: https://www.legacysurvey.org/viewer?ra=190.64423&dec=14.71295&layer=ls-dr10&zoom=15

## 3. GAIA5821046558716758016 (estranho; fonte arquivo_escorefraco)
- RA/Dec 245.14120 -68.53626; tags: nan
- m_AB(max)=12.85; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 1.04801 (percentil 1.00 na sua fonte): pmin=8.95e-06; tipo_STAR(-1); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad;ned_ctx:NED:WISEA J162034.03-683212.0(?)
- Viewer: https://www.legacysurvey.org/viewer?ra=245.14120&dec=-68.53626&layer=ls-dr10&zoom=15

## 4. ZTF26acojzak (bonito; fonte ztf)
- RA/Dec 8.11986 -9.32709; tags: nan
- alertas/detecções 9; intervalo 14 d
- Escore 2.99 (percentil 0.87 na sua fonte): v04_p=0.60(AUC_teste_BTS 0,78; janela 14 d); janela_incompleta; anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026anxf, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026anxf;nao_checado_simbad;hospedeira:NED:SDSS J003228.78-091937.0(G)
- Viewer: https://www.legacysurvey.org/viewer?ra=8.11986&dec=-9.32709&layer=ls-dr10&zoom=15

## 5. ZTF26acoocpx (bonito; fonte ztf)
- RA/Dec 126.77376 +22.60026; tags: nan
- alertas/detecções 16; intervalo 21 d
- Escore 3.61 (percentil 0.91 na sua fonte): v04_p=0.66(AUC_teste_BTS 0,78; janela 21 d); janela_incompleta; anterioridade_nao_checada(-3)
- Novidade: JÁ REPORTADO no TNS como AT2026arxw, sem tipo; não é achado nosso
- Filtro de conhecidos: tns_sem_tipo:AT2026arxw;nao_checado_simbad;hospedeira:NED:SDSS J082705.71+223559.3(G)
- Viewer: https://www.legacysurvey.org/viewer?ra=126.77376&dec=22.60026&layer=ls-dr10&zoom=15

## Já classificados no TNS (não são achado nosso; servem para stories com o nome oficial)

- LSST171339189293416518: AT 2026anoc; RA/Dec 51.95693 -28.81033
- ZTF26aclxjsi: 2026angx(Ia); RA/Dec 5.22069 +20.27249
- ZTF26acmropy: 2026amzc(Ia); RA/Dec 132.18426 +9.72077
- ZTF26acmgxgu: 2026anit(Ia); RA/Dec 195.01229 +22.04958
- ZTF26acjnuuf: 2026almf(SN); RA/Dec 121.38368 +22.92805
- ZTF26acklxcy: 2026amku(II); RA/Dec 119.48601 +30.02742
- ZTF26ackxajp: 2026amvl(Ia); RA/Dec 129.19729 +3.89265
- ZTF26ackbkrs: 2026amgv(II); RA/Dec 221.03683 +1.19952
- ZTF26acmanpa: AT2026anqh(TDE?); RA/Dec 12.24473 +12.28443

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.