# Caçador diário de objetos exóticos, v0.3 (18/12/2026)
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

## Atualização v0.3 (18/12, mesmo dia)
- Fontes: Rubin (Fink), ZTF (ALeRCE: objetos novos <=30 d, ndet>=6, classes estelares/periódicas/asteroides removidas), arquivo (ANOM-PIX top 60 por pmin; ESCORE-FRACO ranking_FA1e-3_uniao.csv top 60 por menor pFA).
- Filtro: SIMBAD Harvard em lotes de 15 cones (disjuntor após 2 falhas; o servidor ficou fora do ar à tarde de 18/12), NED TAP como complemento/fallback (só tipos SN/Nova/QSO/AGN/estrela contam como "conhecido"; galáxia = hospedeira, não exclui), Gaia, registro_conhecidos (IDs Gaia, 101).
- Calibração: ver calibracao/LEIAME.md. O primeiro escore ZTF anticorrelacionava com o controle (AUC 0,25); corrigido depois de ver o resultado. Controle atual é circular; sem rótulo espectroscópico independente.
- Duração ~25 min por rodada com SIMBAD fora; figura: cutouts do Rubin via Fink falham de forma intermitente (HTTP 500).
- Entrega diária: tarefa agendada 7h44 BRT.
- BTS-RETRO r01 (18/12): AUC 0,69 [0,64–0,75] do escore ZTF, mas só o termo "classe rara do ALeRCE" discrimina (sem ele AUC 0,505). Rodada de amanhã usa v0.3 sem reajuste de pesos (prereg c3680bef…); ZTF = ranking, não detecção independente.
- v0.4 (18/12): escore ZTF = probabilidade do modelo logístico de features instantâneas (30 d), prereg 5ef4a541…, AUC 0,776 [0,716–0,833] em teste BTS disjunto (n=402), baselines 0,59 e 0,44. Substitui o escore v0.3 do ZTF na rodada (modelo em modelo_v04/, requer scikit-learn; sem ele cai para v0.3). Rubin e arquivo seguem sem calibração.
- Teste prospectivo (pedido Lumia, FILA A3012, 18/12): a cada rodada o Caçador congela em prospectivo/ o POOL de não conhecidos com escore, idade, método (v04/fallback_v03/não calibrado) e top-k, com hash do pool e do código e ledger encadeado (LEDGER.jsonl). `python3 prospectivo.py --dias 7,14,30` lê rótulos posteriores (BTS; abstenção = sem rótulo) e calcula precisão@k, cobertura, taxa-base e fallback. Primeiro congelamento real: rodada de 19/12. Sem retreino nem gate. O relatório diário traz "RANKING NÃO CALIBRADO". A AUC 0,776 não se aplica ao top-k diário.
- Ajuste A3014 (18/12): rótulo por DATA-LIMITE real. Cada rodada grava snapshot datado do BTS (prospectivo/bts_snapshots, sha256 em SNAPSHOTS.jsonl). Para o lote de D e janela w, prospectivo.py usa só o snapshot mais recente com D <= data <= D+w; rotulados já no snapshot de D são excluídos; janela imatura ou sem snapshot => "nao_avaliavel" (nunca usa rótulo atual); cadeia/pool/snapshot adulterado => avaliação INVALIDADA (exit 2). Regressão: test_prospectivo.py (rótulo liberado em d20 não entra em d7/d14; cadeia quebrada invalida). Sem snapshot histórico, nada de precisão por prazo antes de 19/12+7.


## 20/12: queda de fontes
Se Rubin ou ZTF volta 0 linhas, a rodada vira RODADA PARCIAL e NÃO congela o pool prospectivo (RODADA_PARCIAL.txt). Em 20/12 Fink/ALeRCE caíram 7h45–8h05 BRT; rodada refeita completa e congelada às ~11:31Z (ledger 20261220, pool 160).

## 21/12
Rodada completa sem queda de fonte; ledger 20261221 (pool 159). SIMBAD Harvard em disjuntor, NED cobriu. Janelas prospectivas ainda imaturas.
