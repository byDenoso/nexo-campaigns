# Caçador diário de objetos exóticos, v0.5 (21/12/2026)
Pedido do Dener 18/12 13h20Z. Fluxo: fontes novas -> filtro "já conhecido" -> escore -> dois funis (estranho / bonito). Rótulo "suspeitamos".
Uso: `pip install numpy pandas matplotlib requests pillow; python3 cacador.py --out DIR --hours 36 --top 5` (~25 min; exige scikit-learn para o modelo ZTF).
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

## v0.5 (21/12, à noite): correção do filtro de conhecidos
- **Defeito (SKY-01 da revisão das pipelines).** Até a v0.4 qualquer objeto com uma galáxia do NED a menos de 3" saía como "já conhecido", o contrário da regra escrita acima (galáxia é hospedeira e não exclui). Nas quatro rodadas gravadas, 132 a 168 objetos por dia foram descartados por isso: deveriam disputar o topo 284, 311, 328 e 307, e disputaram 143, 179, 160 e 159. O topo 5 muda nos quatro dias.
- **Regra nova (`eh_conhecido`).** O motivo é lido item a item. Excluem: sistema solar, registro_conhecidos, TNS, BTS com tipo espectroscópico, estrela do Gaia (paralaxe/erro > 5), tipos conhecidos do SIMBAD e do NED. Não excluem: hospedeira e contexto do NED.
- **Gaia em blocos e em série.** Até 15 posições por consulta, uma consulta por vez. A ESA recusa parte das consultas simultâneas: das 36 posições sem resposta no ensaio, 24 falharam de novo com três consultas ao mesmo tempo e as 36 responderam em série. Bloco que falha é repetido em blocos de 5 e depois um a um.
- **Disjuntor do SIMBAD vale para a rodada.** Depois de cair, cada fonte nova faz uma sondagem só (o NED cobre). Antes cada fonte gastava 3,5 min esperando.
- **Beleza.** Campo com imagem em uma banda só (tudo vermelho) recebe nota 0.
- **Veto fora do ar.** Se Gaia ou SIMBAD/NED falhar em mais de 10% dos objetos de uma fonte, a rodada sai como PARCIAL e o lote prospectivo não é congelado. Refazer mais tarde.
- **Livro prospectivo.** Cada linha nova traz `versao` e `regra_conhecidos`. Os lotes de 19 a 21/12 são da v0.4 e não foram alterados: calcular a precisão@k separada por versão. Uma segunda rodada no mesmo dia não regrava o lote congelado.
- Os pesos do escore e o modelo ZTF não mudaram. `python3 test_conhecidos.py` cobre a regra nova, as falhas de serviço e a nota de beleza. A versão anterior está em `cacador_v04_20261221.py`.
- **Lote de 20/12.** Foi congelado com 35% a 58% dos objetos sem resposta do serviço de veto, conforme a fonte. Pela regra nova teria saído como PARCIAL: declarar ao calcular a precisão@k desse dia.
- **SKY-14 (aviso, 21/12 à noite).** O ALeRCE devolve no máximo 200 objetos por classificador e o Fink 1000 por etiqueta. Consulta no teto agora grava `TRUNCADO` no log e no ledger, a faixa "COBERTURA TRUNCADA" no relatório e o campo `truncado` no livro prospectivo. Não bloqueia o congelamento. Em aberto: paginar até esgotar (mudaria o pool, pede versão nova).
- **Precisão@k por versão.** `prospectivo.py` traz `versao` e `veto_max_sem_checagem` em cada linha, soma por versão e janela (lotes com veto incompleto à parte) e avisa: o lote de 20/12 foi congelado com 35% a 58% sem checagem. Testes: `test_prospectivo.py`, `test_teto.py`. Código anterior: `cacador_v05_20261221.py`, `prospectivo_v1_20261218.py`.
- **Ensaio completo (21/12, 22h22Z a 22h42Z).** 360 objetos, 4 sem resposta do veto (1%), 314 disputam o topo (159 na rodada da manhã com a v0.4), 20 min com o Gaia muito carregado. Lote congelado só na pasta de ensaio; o livro real não foi tocado. A repetição em resposta 503 entrou logo depois, com teste próprio e 180 de 180 posições respondidas.

## 22/12
Primeira rodada diária da v0.5 na tarefa agendada: completa, lote 20261222 congelado às 11:07Z (317 disputam o topo, 0 sem checagem de veto). Tetos atingidos: `fink_extragalactic_new_candidate` (1000) e `alerce_stamp_classifier` (200). SIMBAD em disjuntor, NED cobriu. Janelas prospectivas imaturas (primeira em 26/12).
- Conferência dos 5: ZTF26acldufr (sobe de 20,2 para 19,6 em g/r em ~10 d, ~3" do centro de galáxia azul; ATAT SNIa 0,90, BHRF SNIIn 0,28) e ZTF26acjntmt (pico r 19,7 em MJD 61383,5, já caindo; ATAT SNIa 1,00) são candidatas a supernova comum, sem espectro. ZTF26aciwuqg é repetida (já entregue): g passou do pico (18,56 em MJD 61392,3; última 18,72).
- Descartados: LSST313972184732663871 (só 2 detecções, a 0,88" uma da outra e separadas por 345 d; a brilhante, z=19,8, é única e tem rastro de 2,1"; objeto em movimento é provável, não provado) e DESI39632936445677367 (S/N 0,76, repetido).
- **Defeito de rótulo, não corrigido no lote:** `nights` é o intervalo entre a primeira e a última detecção, não o número de noites. "346_noites(+2)" são 2 noites. O ponto (+2) valeria do mesmo jeito (>= 2 noites), mas o texto engana e duas detecções isoladas não provam persistência. Corrigir na próxima versão, junto com a repetição de objetos já entregues.

## 23/12
Rodada completa, lote 20261223 congelado às 10:59Z (319 disputam o topo, 0 sem checagem de veto). Tetos: os mesmos de 22/12. **Sem céu novo:** o último dado dos corretores é o mesmo de ontem (ZTF MJD 61395,23; Rubin 61396,30; o Fink devolve 0 alertas depois de 22/12 08h UT). O top 5 prospectivo é idêntico ao de 22/12: os dois lotes não são independentes e isso deve ser declarado na precisão@k.
- Fora do top 5, conferidos à mão (escolha pós-hoc): **ZTF26aclwuch** (~5" do núcleo de galáxia com photo-z 0,092 [0,078–0,106]; sobe em r 19,73 → 19,52 e i 20,32 → 19,54; M_r ~ −18,6; supernova comum candidata) e **ZTF26acjtjpd** (classificadores do ALeRCE dizem SLSN, ATAT 0,95; photo-z 0,106 [0,084–0,132] dá M_r ~ −18,7, luminosidade comum, não superluminosa se o photo-z valer; drb 0,90, curva plana ~15 d, no núcleo: AGN não excluído).
- ZTF26acldufr: photo-z 0,116 dá M_g ~ −19,1, compatível com SN Ia comum.
- Descartados: LSST313972184732663871 e DESI39632936445677367 (motivos de 22/12); ZTF26acohmqu e ZTF26acohyvy são quasares prováveis (fonte pontual azul na posição, W1−W2 ≈ 1,2 e 1,0 em Vega, photo-z ~1,7, brilho oscilando sem tendência). O modelo v0.4 não teve AGN no treino e dá nota alta a eles: candidato a filtro na próxima versão (PSF + W1−W2 > 0,8).
- Photo-z do Legacy Survey pelo TAP do Data Lab: usar caixa em ra/dec com BETWEEN; CONTAINS/CIRCLE dá erro. Magnitudes absolutas com H0=70, sem extinção nem correção K.

## v0.6 (24/12): veto pelo TNS
- **Defeito.** O caminho do ZTF nunca consultou o TNS (coluna `tns` sempre vazia; o TNS exige credencial e só entrava pelo Fink, no Rubin). Conferência de 24/12 com a lista pública `rochesterastronomy.org/snimages/sndate.html` (43.915 linhas, 3"): já constavam 48 de 51, 42 de 46, 42 de 44, 80 de 105 e 85 de 108 objetos ZTF dos lotes de 19 a 23/12 (76% a 95%), contagem em `prospectivo/anotacao_tns_20261224.csv`. É a situação de 24/12, não a da hora do congelamento. Lotes e livro não foram alterados.
- **Entregues como novos por engano:** ZTF26aciwuqg = AT2026akvs; ZTF26acicvir = AT2026akly; ZTF26acivmqv = SN 2026akwl (Ia); ZTF26acldufr = AT2026anad; ZTF26acjntmt = AT2026amkd; ZTF26aclwuch = AT2026angy; ZTF26acjtjpd = AT2026amgz.
- **Regra nova.** Com tipo no TNS: conhecido, sai do ranking e vai para a seção "Já classificados" do relatório. Reportado sem tipo (`tns_sem_tipo:`): segue no ranking, porque é o caso que o modelo foi treinado para ordenar, mas o relatório diz "JÁ REPORTADO". Lista fora do ar: `nao_checado_tns`, e a rodada vira PARCIAL.
- **Resíduo de subtração.** ZTF com drb mediano < 0,5 sai na fonte (24/12: 94 de 136, estrelas saturadas).
- **Texto.** O campo `nights` aparece como intervalo em dias. Testes: `test_tns.py`. Código anterior: `cacador_v05_20261224.py`.
- **Limite.** A lista é um espelho: um reporte de poucas horas pode faltar.

## 24/12
Três execuções (10:44Z e 11:58Z com a v0.5, em `tentativa1_1044Z/` e `tentativa2_1158Z/`; 12:15Z com a v0.6), todas PARCIAIS: o Rubin não tem alerta no Fink desde 22/12 e a Gaia (ESA) recusou metade das consultas de uma fonte. **Sem lote congelado hoje.** Enquanto o Rubin estiver parado nenhuma rodada congela: decidir se fonte vazia por falta de observação deve bloquear.
- **Candidato fora do TNS: ZTF26acoocpx** (126,77369 +22,60030; ~1,5" de SDSS J082705.71+223559.3, galáxia sem z no NED). g 20,34 ± 0,18 (MJD 61394,5) → 19,20 ± 0,20 (61398,4). Só a última é alerta firme (drb 0,9998), em noite ruim (limite 19,0, mais raso que a medida); as cinco anteriores são medidas fracas (rb 0,24 a 0,53). Estrela variável, supernova jovem e flutuação seguem abertas. Precisa de outra noite.
- ZTF26aclvpaj (drb 0,51, três diferenças negativas) e ZTF26acktcjx (drb 0,69, a ~6" da referência, saltos entre filtros) são artefatos prováveis.
- Já conhecidos que o topo pegou: ZTF26acjulza = SN 2026alof (II, NGC 1888) e ZTF26acityte = SN 2026akux (Ic-BL, NGC 283), 1º e 4º dos 42 do ZTF pelo escore.

### Adendo da Lumia (24/12, FILA 4983 e 4984)
- Os sete objetos da errata têm recibo oficial do TNS anterior a 19/12 (22/11 a 14/12). A data em que ficaram públicos não está demonstrada, por isso a contagem de 24/12 é retrospectiva.
- O espelho é parcial: não achar um objeto nele não prova ausência no TNS (vale para ZTF26acoocpx). O relatório passa a dizer "ausente da lista pública consultada". Na próxima versão, usar a base oficial e os deltas da frente NEXO Radio (local ainda não encontrado aqui), com data de corte gravada no selo.

### 24/12, 4a tentativa (14:21Z, pedido do Dener)
PARCIAL de novo: Rubin/Fink sem alertas depois de 22/12; SIMBAD fora do ar e NED/Gaia incompletos (ZTF 15/71 e escorefraco 15/60 sem checagem; antes 30/60 no escorefraco). Lote NAO congelado. ZTF 71 objetos (antes 42), dados ate MJD 61398,5.
- Destaque: ZTF26acmirpu = AT2026anns (ja reportado, sem tipo). g 20,58 -> 18,79 em 10 d (MJD 61388,2 a 61398,2), 10 deteccoes, drb mediano 0,9997, a 1,8" do centro da galaxia hospedeira azul. O classificador de recorte do ALeRCE da "bogus" p=0,52; dez deteccoes em tres bandas pesam contra.
- Ausentes da lista publica e conferidos: ZTF25acrmtgc = quasar SDSS z=0,612; ZTF26acixpsd (z=0,375) e ZTF25acjbkvn (z=0,335) no nucleo de galaxias, variacao estocastica (provavel nucleo ativo). Nenhum novo.
- ZTF26acoocpx: sem deteccao nova desde MJD 61398,4; segue em espera.

### 25/12 (3 rodadas: 10:44Z, 11:02Z, 11:20Z)
PARCIAL nas tres, lote NAO congelado: o NED caiu em ondas e deixou >10% sem checagem em fontes diferentes (Rubin 30/95; depois ZTF 30/84; depois arquivos). Cada fonte ficou completa em pelo menos uma rodada, mas nenhuma rodada ficou completa sozinha. Proposta (v0.7, so para a frente): guardar a resposta do veto por posicao no dia e reaproveitar na nova tentativa.
- Rubin voltou no Fink: 95 objetos, ate MJD 61399,33. ZTF sem noite nova (ultimo dado MJD 61398,58).
- CANDIDATO: LSST171374281772499036 (7,81136 -43,68285), suspeitamos de supernova. 5 deteccoes em 2 noites (MJD 61396,04 e 61399,06), confiabilidade 0,80 a 0,998. Fluxo da diferenca em i 2191+-329 -> 3322+-251 e 3633+-261 nJy (23,05 -> ~22,55 mag, subida de 3,4 sigma); g ~22,83. Galaxia hospedeira fraca (NED SSTSL2 J003114.97-434100.7 a ~3,7", talvez outra fonte). Ausente do espelho parcial do TNS. Photo-z nao obtido (Data Lab fora do ar).
- DESCARTADOS: 4 faint_trails (RA ~136, Dec ~-10,6) colineares a 0,04" ao longo de 18': rastro de satelite. LSST171387541365194817 = quasar (z 0,372). DESI39632936445677367 = ruido (ja descartado). GAIA5821046558716758016 sem imagem.
- ZTF26aciwuqg = AT2026akvs (ja reportado) passou do maximo (g 18,56 -> 18,84). ZTF26acoocpx sem deteccao nova.

## v0.7 (25/12): veto validado e cache do dia
Parecer da Lumia (FILA 20261225-LUMIA-CACADOR-NED-CACHE-PARECER) apontou dois falsos "vazio" na v0.6, confirmados no codigo de producao: (1) separacao calculada por subtracao bruta de RA falhava na virada 360/0 (NED e SIMBAD; a Gaia ja tratava); (2) HTTP 200 com erro declarado e data=[] era lido como vazio (NED, SIMBAD e Gaia).
- `sep_as`: separacao esferica (haversine). `linhas_tap`: rejeita erro, OVERFLOW, colunas ausentes, linha incompleta ou sem posicao; rejeicao vira None (nao_checado).
- `com_cache`: guarda em cache_veto/AAAAMMDD.json so respostas validas, com chave servico, raio e posicao (6 casas); vale para o mesmo dia UTC e a mesma versao. Falha nunca e guardada. Refazer a rodada no dia repete so o que falhou.
- `test_veto.py`: a v0.6 falha nos testes de posicao e de status, a v0.7 passa. Impacto do caso 1 nas rodadas gravadas: nenhuma das 1.037 posicoes consultadas esta a menos de 3" de RA 0. Impacto do caso 2: nao mensuravel (a v0.6 nao gravava a resposta bruta).
- v0.6 preservada em cacador_v06_20261225.py. Vale so para a frente.

### 25/12, 4a e 5a rodadas (v0.7, 13:44Z e 14:17Z)
A 5a reaproveitou as respostas da 4a e ficou completa: lote de 25/12 CONGELADO com v0.7 (pool 216). O 5o do top-k (LSST171387543923720317) e um dos quatro rastros de satelite ja identificados: conta como erro do ranking, nao foi retirado.

## v0.8 (25/12): estado por servico no veto
Parecer da Lumia (FILA 20261225-LUMIA-CACADOR-V07-INTEGRACAO-PARECER): ate a v0.7, SIMBAD fora do ar com NED vazio (ou o inverso) saia como "checado, vazio". Confirmado no codigo de producao.
- Cada servico guarda o seu estado: nao_checado_simbad, nao_checado_ned, nao_checado_simbad_ned, nao_checado_gaia, nao_checado_tns. O ledger ganha `sem_resposta` por servico. Um veto positivo exclui o objeto mesmo com outro servico fora, e o objeto excluido nao conta como falta.
- `test_veto.py` ganhou `test_integracao` (veto, escore, gate de 10%).
- CONSEQUENCIA: com o SIMBAD fora do ar, a rodada sai PARCIAL e nao congela lote. Em 25/12 o espelho de Harvard nao respondeu e o CDS devolvia "Page unavailable" (404).
- IMPACTO NA RODADA DE 25/12: o SIMBAD nao respondeu para nenhum objeto do Rubin, do ZTF e do ANOM-PIX. Pela regra nova ficariam sem checagem completa 91/95, 81/84, 56/60 e 8/60 (contas com as respostas guardadas do dia; ZTF sem reaplicar TNS e BTS, logo e um teto). O lote de 25/12 (v0.7) fica como esta, sem reabrir: declarar esta falta na precisao@k, separado por versao.
- QUANTO O SIMBAD FAZ FALTA: onde os dois responderam (30 objetos do escorefraco), 4 foram excluidos so pelo SIMBAD, todos estrelas variaveis. Sem medida para Rubin e ZTF.
- Lotes anteriores: so a rodada de 19/12 tem exclusoes pelo SIMBAD em numero (20); 20 a 23/12 tem 0 ou 1, coerente com o SIMBAD fora do ar.

### 26/12 (v0.8, 10:46Z, rodada no disco local)
/mnt/project-files sem espaco: rodada feita em copia local (NEXO_FILES=/home/user/pf) e guardada no Drive e no repositorio. PARCIAL: SIMBAD fora do ar em todas as fontes, NED sem resposta em 30/120 (Rubin), 15/84 (ZTF) e 15/60 (escorefraco). Lote NAO congelado. TRUNCADO: Fink extragalactic_new_candidate (1000). Rubin com 345 objetos ate MJD 61400,36; ZTF sem noite nova desde MJD 61398,58.
- CANDIDATO: LSST171391909196464373 (98,62399 -57,21468), suspeitamos de supernova. 4 deteccoes em 38 min na noite de 25/12 (MJD 61400,177 a 61400,204), confiabilidade 1,0, parado dentro de ~0,02". Diferenca: i 20,75, z 21,02. A ~1" de uma fonte fraca e extensa do Legacy Survey (hospedeira possivel). Sem fonte Gaia a 2", nada no NED a 5", ausente do espelho parcial do TNS a 5". SIMBAD nao respondeu. Uma noite so.
- AT 2026aqch = LSST171387516688007230 (ja reportado, sem tipo): fora do centro de uma galaxia azul, z 20,74 -> 20,54 em 1 dia, i 20,46. Bom para stories.
- LSST171374281772499036 (25/12): sem observacao nova.
- DESCARTADOS: LSST171387532288197025 (z sobe 23% no fluxo total em 1 d, ponto azul com fonte Gaia: provavel quasar ou estrela variavel); LSST171387516577906829 (ponto azul com fonte Gaia, idem); ZTF25acrmtgc = quasar z 0,612; GAIA5821046558716758016 sem imagem.
- PROSPECTIVO, 1a janela madura (lote 19/12, v0.4, 7 d): 16 de 50 objetos ZTF ganharam tipo (32%), nenhum exotico; os 2 ZTF do top-k seguem sem tipo. precisao@k indefinida: nao conclui nada.

### 27/12 (v0.8, 11:15Z, disco local; /mnt ainda sem espaco)
PARCIAL: SIMBAD fora do ar; NED e Gaia responderam para Rubin (Gaia 119/120) e ZTF, NED incompleto no arquivo. Lote NAO congelado. TRUNCADO: Fink extragalactic_new_candidate (1000). Ceu novo: Rubin ate MJD 61401,19; ZTF ate MJD 61401,36.
- CANDIDATOS (suspeitamos de supernova; sem fonte Gaia, ausentes do espelho parcial do TNS a 5"; SIMBAD nao respondeu):
  - LSST171391907913532053 (88,47639 -63,27136): 3 deteccoes em 2 noites, confiabilidade 1,0, i 21,44 -> 21,65 em 1 d, z 21,78; na borda de uma galaxia avermelhada, campo da Grande Nuvem de Magalhaes.
  - ZTF26aclxanh (1,72323 +3,06809): 3 alertas firmes (MJD 61388,1 e dois em 61401,1), r 20,1 a 20,4, a ~3" do centro de uma galaxia.
  - ZTF26acoqdqb (21,16244 -15,43088): so 1 alerta firme, g ~19,75 estavel; a ~0,9" do centro de uma galaxia compacta azul. Mais fraco: nucleo ativo tambem explica.
- AT 2026amrv = ZTF26acjtggr (ja reportado, sem tipo): sem galaxia visivel no Legacy Survey; r 20,63 -> 19,61 em 27 d. Subida longa sem hospedeira visivel: vale acompanhar (supernova superluminosa e uma das hipoteses).
- Sem observacao nova: LSST171374281772499036, LSST171391909196464373, ZTF26acoocpx.
- DESCARTADOS: ZTF23abqtaqd, ZTF26acoqxak, ZTF26acossur, ZTF26acosttp (pontos azuis com fonte Gaia: provaveis quasares); LSST171387527831224480 (nucleo de galaxia, brilho estavel); LSST171391908376477773 (faint_trail de 1 alerta); GAIA5821046558716758016 (sem imagem). ZTF26acmkmpq sem imagem do Legacy Survey, perto do plano da Galaxia: nao avaliado.
- PROSPECTIVO 7 d (v0.4): lote 20/12 com 17/46 tipados, 0 exoticos, 0 dos 2 ZTF do top-k tipados; congelado com 35% a 58% sem checagem. Nao conclui.

### 28/12 (v0.8, /mnt voltou a aceitar gravacao; estado local de 26-27/12 copiado para ca)
COMPLETA: SIMBAD voltou (4 passadas; a 1a veio com Rubin vazio). Lote congelado 11:09Z (pool 248). RODADA_PARCIAL.txt na pasta e resto das passadas anteriores. TRUNCADO: Fink extragalactic_new_candidate (1000) e ALeRCE stamp (200). Ceu novo: Rubin ate MJD 61402,3; ZTF 61402,15.
- SUSPEITAMOS DE SUPERNOVA (ausentes do espelho parcial do TNS, sem SIMBAD/Gaia): ZTF26acoocpx (126,77368 +22,60029; r 20,9 -> 19,0 em 20 d, 11 deteccoes, 3 alertas firmes, drb 0,9999; fonte fraca a ~1,8"; alternativa: variavel cataclismica). Mais fracos: LSST171391877808390248 (58,77736 -49,74568; r 22,4 z 22,5) e LSST171387528610840787 (118,69452 -71,05271; i 22,1), sem hospedeira visivel.
- ERRATA 27/12: ja estao no TNS, sem tipo: ZTF26aclxanh = AT 2026aqqr e ZTF26acoqdqb = AT 2026aqql (descoberta datada de 14/12, ou seja, antes da nossa mensagem que os dizia ausentes); LSST171391907913532053 = AT 2026ardv; LSST171391909196464373 = AT 2026aqln; LSST171374281772499036 = AT 2026apxq. Nenhum e achado nosso.
- Top-k: AT 2026aqir, AT 2026anmt (ja reportados); DESI39632936445677367 (repetido); GAIA973992071839828608 (estrela); LSST171391905785446540 (fonte preexistente, razao ciencia/diferenca ~4).
- PROSPECTIVO 7 d: lote 21/12 (v0.4) 16/44 tipados, 0 exoticos, 0 dos 2 ZTF do top-k tipados. Nao conclui.

### 29/12 (v0.8, disco local: /mnt cheio de novo as 11:05Z, a 1a passada caiu com ENOSPC ao gravar)
PARCIAL: SIMBAD fora (Harvard sem resposta, CDS 404). Lote NAO congelado. TRUNCADO: ALeRCE stamp (200). Ceu novo: Rubin e ZTF ate MJD 61403,1.
- Nenhum candidato forte hoje: os do Rubin ausentes do espelho e com 3+ alertas sao fracos (r/i 22,7 a 23,8, curva plana ou em queda, ou fonte preexistente). Nada entregue como candidato.
- Os 3 de 28/12 entraram no TNS sem tipo: ZTF26acoocpx = AT 2026arxw; LSST171391877808390248 = AT 2026asau; LSST171387528610840787 = AT 2026asdo.
- AT 2026amrv sem deteccao nova (MJD 61401,16).
- PROSPECTIVO 7 d: lote 22/12 (v0.5) 19/105 tipados, 0 exoticos, top-k ZTF sem tipo. Nao conclui. (22 e 23/12 tem o mesmo top 5.)

### 30/12 (v0.8, rodada em disco local; /mnt voltou a gravar)
COMPLETA na 2a passada (SIMBAD voltou). Lote congelado 10:57Z (pool 195). TRUNCADO: ALeRCE stamp (200). Rubin ate MJD 61404,4; ZTF parado em 61403,1 (sem ceu novo).
- Nenhum candidato forte. LSST171405084080996450 (54,13666 -27,76205; r 22,6) e LSST171391894755475497 (r 23,4) fracos demais; LSST171400679922335804 (no top-k) e fonte azul pontual preexistente; DESI repetido; GAIA sao estrelas (paralaxe).
- PROSPECTIVO 7 d: lote 23/12 (v0.5) 23/108 tipados, 0 exoticos, top-k ZTF sem tipo. Nao conclui (mesmo top 5 de 22/12).

### 31/12 (v0.8, disco local, copiado para /mnt)
PARCIAL: SIMBAD fora (Harvard sem resposta). Lote NAO congelado. TRUNCADO: Fink extragalactic_new_candidate (1000). Rubin ate MJD 61405,34 (visita ao campo COSMOS); ZTF parado em 61403,1.
- SUSPEITAMOS DE SUPERNOVA: LSST171413896918728712 (151,48682 +2,48928; g 19,9 r 20,0 i 20,0 z 20,5 numa so noite; a ~0,9" do centro de galaxia com photo-z SDSS 0,104, M~-18,5; ausente do espelho parcial do TNS, sem Gaia/ZTF; SIMBAD nao respondeu; alternativa: nucleo ativo).
- Mais fraco, sem hospedeira visivel: LSST171413925378129942 (149,66863 +0,8374; i 21,9).
- Nenhum lote prospectivo amadureceu hoje.

### 01/01/2027 (v0.8, disco local, copiado para /mnt)
PARCIAL: SIMBAD fora; ZTF sem dado novo (ultimo MJD 61403,1). Lote NAO congelado. TRUNCADO: Fink (1000). Rubin ate MJD 61406,36.
- DEFEITO para a proxima versao: com a janela lastmjd>=agora-3 d vazia, fonte_ztf falha com KeyError 'oid' em vez de relatar fonte vazia.
- LSST171413896918728712 (31/12) subiu em todas as bandas (i 20,01 -> 19,85) e entrou no TNS como AT 2026atwh, sem tipo. Nao e achado nosso.
- Sem candidato forte: top-k Rubin sao rastros (faint_trails, 1 alerta), top-k de arquivo sao estrelas; pontos sem hospedeira de uma noite em COSMOS (i 21,8 a 22,4) sem cor nem curva; LSST171409523137315038 e estrela vermelha.
- PROSPECTIVO 7 d: lote 25/12 (v0.7) 3/43 tipados (7%), 0 exoticos. Cobertura abaixo de 10%: nao conclui.

### 02/01/2027 (v0.8)
COMPLETA para SIMBAD/NED/Gaia; lote congelado 10:51Z (pool 194) SEM a fonte ZTF: declarar ao avaliar este lote. TRUNCADO: Fink (1000). Rubin ate MJD 61407,34; ZTF sem dado desde 61403,1.
- CORRECAO: fonte que da erro agora entra em parcial (lote nao congela) e janela ZTF vazia vira fonte vazia (antes KeyError 'oid'). test_fonte_parcial.py (falhava antes). Copia anterior: cacador_v08_20261225.py.
- Sem candidato forte: top-k sao rastro, DESI repetido e estrelas Gaia; novos do Rubin fracos (22,1 a 23), uma noite.
- PROSPECTIVO 14 d: lote 19/12 (v0.4) 17/50 tipados (34%), 0 exoticos, top-k ZTF sem tipo. Nao conclui.
