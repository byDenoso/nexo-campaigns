# Caçador diário NEXO, 20261224 (v0.5)

> **RODADA PARCIAL: o serviço de veto falhou para mais de 10% dos objetos em arquivo_escorefraco.** Lote prospectivo não congelado; refazer.

> **RODADA PARCIAL: fontes fora do ar (rubin).** Lote prospectivo não congelado.

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS/SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: ztf: 120 consultados, 1 conhecidos; arquivo_anompix: 60 consultados, 4 conhecidos; arquivo_escorefraco: 60 consultados, 23 conhecidos.

> **COBERTURA TRUNCADA: alerce_stamp_classifier bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. ZTF26acjulza (estranho; fonte ztf)
- RA/Dec 80.64587 -11.50159; tags: nan
- alertas/detecções 22; noites/dias 18
- Escore 8.24 (percentil 1.00 na sua fonte): v04_p=0.82(AUC_teste_BTS 0,78; janela 18 d); janela_incompleta
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=80.64587&dec=-11.50159&layer=ls-dr10&zoom=15

## 2. DESI39632936445677367 (estranho; fonte arquivo_anompix)
- RA/Dec 238.95911 +32.65790; tags: GALAXY z=0.955
- alertas/detecções 1; noites/dias 1
- Escore 2.5225 (percentil 0.94 na sua fonte): pmin=0.003
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=238.95911&dec=32.65790&layer=ls-dr10&zoom=15

## 3. GAIA1664907964505067520 (estranho; fonte arquivo_escorefraco)
- RA/Dec 208.31596 +63.76269; tags: G=14.9 plx/e=-4.8
- m_AB(max)=14.94; S/N=nan; alertas/detecções 1; noites/dias 1; rms posição 0.00"
- Escore 2.98996 (percentil 1.00 na sua fonte): pmin=1.02e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Filtro de conhecidos: hospedeira:NED:PG 1351+640(G);Gaia_fonte_sem_plx:1664907964505067520
- Viewer: https://www.legacysurvey.org/viewer?ra=208.31596&dec=63.76269&layer=ls-dr10&zoom=15

## 4. ZTF26aconijy (bonito; fonte ztf)
- RA/Dec 20.21704 +11.45534; tags: nan
- alertas/detecções 21; noites/dias 29
- Escore 3 (percentil 0.76 na sua fonte): nao_estelar(+1); 21_deteccoes(+1); 29_d_de_historia(+1); v03_sem_curva
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=20.21704&dec=11.45534&layer=ls-dr10&zoom=15

## 5. ZTF26acoohid (bonito; fonte ztf)
- RA/Dec 64.86214 +5.90665; tags: nan
- alertas/detecções 21; noites/dias 29
- Escore 3 (percentil 0.76 na sua fonte): nao_estelar(+1); 21_deteccoes(+1); 29_d_de_historia(+1); v03_sem_curva
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=64.86214&dec=5.90665&layer=ls-dr10&zoom=15

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.