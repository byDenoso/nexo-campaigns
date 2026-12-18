# Caçador diário de objetos exóticos, v0.1 (18/12/2026)
Pedido do Dener 18/12 13h20Z. Fluxo: fontes novas -> filtro "já conhecido" -> escore -> dois funis (estranho / bonito). Rótulo "suspeitamos".
Uso: `pip install numpy pandas matplotlib requests pillow; python3 cacador.py --out DIR --hours 36 --top 5` (~4 min).
Fonte v0.1: alertas Rubin via Fink (api.lsst.fink-portal.org: tags extragalactic_new_candidate, hostless_candidate, faint_trails; cutouts por GET).
Filtro: SIMBAD (espelho Harvard, 3"), Gaia DR3 (ESA TAP, 1,5"; paralaxe/erro>5 = estrela), TNS/SSO via colunas do Fink, registro_conhecidos (gancho, vazio na v0.1). Falha de consulta = "nao_checado" (penaliza, nunca vira "novo").
Qualidade: sem dipolo/saturação/rastro/borda, S/N>=8, reliability>=0,9. Movimento: rms de posição entre alertas >0,5" = possível asteroide (-3).
Escore (aditivo, NÃO calibrado): sem hospedeira +2, variação rápida +2, m<19,5 +1, rastro +1, >=3 alertas +1, S/N>30 +1, >=2 noites +2 (1 noite -1), Gaia sem paralaxe -1, não checado -3.
Funil bonito: beleza heurística 0-1 (saturação+gradiente+cobertura) do cutout Legacy Survey DR10 entre os 40 melhores do escore; humano decide.
## Declaração de exposição
Primeira rodada (run1) rodou com escore sem movimento/noites e mostrou 5 candidatos de uma noite e possivelmente móveis; o escore atual foi corrigido depois de ver esse resultado (exploratório, nenhum corte congelado). Cortes e pesos precisam de injeção-recuperação e prereg antes de qualquer claim.
## Limites conhecidos (v0.1)
- Campo COSMOS/primeiras épocas: ~85% dos 120 consultados têm >=2 noites e não estão em SIMBAD; "novo" aqui domina por falta de histórico, não por exotismo.
- Stamps Science e Difference do Fink saem idênticos nos 5 casos vistos (template provavelmente vazio): sem comparação com a imagem de referência.
- Sem ZTF, sem releases de dados (DESI/Euclid/Gaia) ainda; ganchos previstos: ANOM-PIX ranking_completo.csv e ESCORE-FRACO.
- Sem espectro: "exótico" = sem contraparte nos catálogos citados.
