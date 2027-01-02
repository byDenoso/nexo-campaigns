# Caçador diário NEXO, 20270101 (v0.8)

> **RODADA PARCIAL: o serviço de veto falhou para mais de 10% dos objetos em rubin, arquivo_anompix, arquivo_escorefraco.** Lote prospectivo não congelado; refazer.

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS por lista pública (3"; tipo exclui, sem tipo é contexto), SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: rubin: 120 consultados, 8 conhecidos; arquivo_anompix: 60 consultados, 4 conhecidos; arquivo_escorefraco: 60 consultados, 24 conhecidos.

> **COBERTURA TRUNCADA: fink_extragalactic_new_candidate bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. LSST170046094899675187 (estranho; fonte rubin)
- RA/Dec 150.30982 +3.26998; tags: faint_trails
- m_AB(max)=20.98; S/N=42; alertas/detecções 1; intervalo 313 d; rms posição 0.00"
- Escore 1 (percentil 0.99 na sua fonte): rastro_fraco(+1); snr>30(+1); 2_ou_mais_noites(intervalo 313 d,+2); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad
- Viewer: https://www.legacysurvey.org/viewer?ra=150.30982&dec=3.26998&layer=ls-dr10&zoom=15

## 2. GAIA5821046558716758016 (estranho; fonte arquivo_escorefraco)
- RA/Dec 245.14120 -68.53626; tags: nan
- m_AB(max)=12.85; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 1.04801 (percentil 1.00 na sua fonte): pmin=8.95e-06; tipo_STAR(-1); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad;ned_ctx:NED:WISEA J162034.03-683212.0(?)
- Viewer: https://www.legacysurvey.org/viewer?ra=245.14120&dec=-68.53626&layer=ls-dr10&zoom=15

## 3. LSST170046100999241877 (estranho; fonte rubin)
- RA/Dec 151.33527 +2.97702; tags: faint_trails
- m_AB(max)=20.31; S/N=52; alertas/detecções 1; intervalo 312 d; rms posição 0.00"
- Escore 1 (percentil 0.99 na sua fonte): rastro_fraco(+1); snr>30(+1); 2_ou_mais_noites(intervalo 312 d,+2); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad
- Viewer: https://www.legacysurvey.org/viewer?ra=151.33527&dec=2.97702&layer=ls-dr10&zoom=15

## 4. GAIA974414524823894400 (bonito; fonte arquivo_escorefraco)
- RA/Dec 108.56285 +45.69886; tags: G=14.9 plx/e=-1.5
- m_AB(max)=14.85; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 0.344548 (percentil 0.96 na sua fonte): pmin=4.52e-06; tipo_STAR(-1); fonte_Gaia(-1); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad;hospedeira:NED:Mrk 0376(G);Gaia_fonte_sem_plx:974414524823894400
- Viewer: https://www.legacysurvey.org/viewer?ra=108.56285&dec=45.69886&layer=ls-dr10&zoom=15

## 5. GAIA973992071839828608 (estranho; fonte arquivo_escorefraco)
- RA/Dec 109.50253 +44.09087; tags: G=15.0 plx/e=-1.4
- m_AB(max)=15.03; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 0.344548 (percentil 0.96 na sua fonte): pmin=4.52e-06; tipo_STAR(-1); fonte_Gaia(-1); anterioridade_nao_checada(-3)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nao_checado_simbad;hospedeira:NED:WISEA J071800.60+440527.1(G);Gaia_fonte_sem_plx:973992071839828608
- Viewer: https://www.legacysurvey.org/viewer?ra=109.50253&dec=44.09087&layer=ls-dr10&zoom=15

## Já classificados no TNS (não são achado nosso; servem para stories com o nome oficial)

- LSST171413899168448562: AT 2026atws; RA/Dec 149.80606 +2.83836
- LSST171418331297873950: AT 2022vny; RA/Dec 132.75111 +6.71660
- LSST171418331647049947: AT 2026oup; RA/Dec 135.48028 +11.21186

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.