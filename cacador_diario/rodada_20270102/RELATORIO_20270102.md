# Caçador diário NEXO, 20270102 (v0.8)

> **RANKING NÃO CALIBRADO.** O escore é um índice de ordenação, não probabilidade de exotismo. A AUC do BTS (0,78) é retrospectiva, em objetos com curva de 30 d; não se aplica ao top-k diário (objetos jovens, pré-filtro e fallback). Validação em curso: teste prospectivo (prospectivo/).

Rótulo: **suspeitamos**. Anterioridade só parcial: SIMBAD/NED (3"), Gaia DR3 (1,5"), TNS por lista pública (3"; tipo exclui, sem tipo é contexto), SSO via Fink, tipos espectroscópicos do ZTF BTS, registro_conhecidos. Galáxia a menos de 3" é contexto (hospedeira), não exclui.

Fontes e filtro: rubin: 120 consultados, 5 conhecidos; arquivo_anompix: 60 consultados, 5 conhecidos; arquivo_escorefraco: 60 consultados, 36 conhecidos.

> **COBERTURA TRUNCADA: fink_extragalactic_new_candidate bateu no teto da consulta (Fink 1000, ALeRCE 200).** Há objetos que não foram vistos; no ALeRCE ficam de fora os de menos detecções.

## 1. LSST170046094899675187 (estranho; fonte rubin)
- RA/Dec 150.30982 +3.26998; tags: faint_trails
- m_AB(max)=20.98; S/N=42; alertas/detecções 1; intervalo 313 d; rms posição 0.00"
- Escore 4 (percentil 1.00 na sua fonte): rastro_fraco(+1); snr>30(+1); 2_ou_mais_noites(intervalo 313 d,+2)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=150.30982&dec=3.26998&layer=ls-dr10&zoom=15

## 2. DESI39632936445677367 (estranho; fonte arquivo_anompix)
- RA/Dec 238.95911 +32.65790; tags: GALAXY z=0.955
- alertas/detecções 1; intervalo 1 d
- Escore 2.5225 (percentil 0.94 na sua fonte): pmin=0.003
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: nada encontrado
- Viewer: https://www.legacysurvey.org/viewer?ra=238.95911&dec=32.65790&layer=ls-dr10&zoom=15

## 3. GAIA973992071839828608 (estranho; fonte arquivo_escorefraco)
- RA/Dec 109.50253 +44.09087; tags: G=15.0 plx/e=-1.4
- m_AB(max)=15.03; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 3.34455 (percentil 0.98 na sua fonte): pmin=4.52e-06; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: hospedeira:ATO J109.5025+44.0908(Sy1);hospedeira:NED:WISEA J071800.60+440527.1(G);Gaia_fonte_sem_plx:973992071839828608
- Viewer: https://www.legacysurvey.org/viewer?ra=109.50253&dec=44.09087&layer=ls-dr10&zoom=15

## 4. GAIA4179610216810868992 (bonito; fonte arquivo_escorefraco)
- RA/Dec 292.87417 -17.89415; tags: G=15.7 plx/e=5.1
- m_AB(max)=15.72; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 2.74692 (percentil 0.44 na sua fonte): pmin=1.79e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J193129.81-175339.0(?);Gaia_fonte_sem_plx:4179610216804745472;Gaia_fonte_sem_plx:4179610216808263040
- Viewer: https://www.legacysurvey.org/viewer?ra=292.87417&dec=-17.89415&layer=ls-dr10&zoom=15

## 5. GAIA6856282145466114560 (bonito; fonte arquivo_escorefraco)
- RA/Dec 309.53564 -21.17632; tags: G=15.6 plx/e=7.2
- m_AB(max)=15.59; S/N=nan; alertas/detecções 1; intervalo 1 d; rms posição 0.00"
- Escore 2.69134 (percentil 0.12 na sua fonte): pmin=2.04e-05; tipo_STAR(-1); fonte_Gaia(-1)
- Novidade: ausente da lista pública consultada (3"; espelho parcial, não prova ausência no TNS), sem tipo no BTS
- Filtro de conhecidos: ned_ctx:NED:WISEA J203808.53-211034.5(?);Gaia_fonte_sem_plx:6856282145464964480
- Viewer: https://www.legacysurvey.org/viewer?ra=309.53564&dec=-21.17632&layer=ls-dr10&zoom=15

## Já classificados no TNS (não são achado nosso; servem para stories com o nome oficial)

- LSST171413896918728712: AT 2026atwh; RA/Dec 151.48682 +2.48928
- LSST171413899629297680: AT 2026atwr; RA/Dec 151.41229 +2.70559

## Limites
- Escores aditivos, ver calibracao/ (injeção-recuperação de controle positivo). Ranking, não detecção.
- Sem espectro: 'exótico' = sem contraparte nos catálogos acima, não = novo tipo.
- Fonte arquivo (ANOM-PIX) tem recall <50% e topo dominado por falhas conhecidas do Redrock; entra só com o filtro Gaia/SIMBAD.
- Metade B lacrada: o registro de conhecidos só fornece IDs de exclusão.