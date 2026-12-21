# Entregar rodada e ficha de frente

Drive = arquivos. FILA = estado oficial. PR = campainha. Nao ha outra fila.
`entregar_rodada.py` e o porteiro que liga os tres: guarda um recibo por entrega e
**recusa o passo seguinte se o anterior nao foi conferido por releitura**. Nao existe
caminho para tocar a campainha antes de o arquivo estar no Drive e a linha na FILA.

Por que e um roteiro de comandos e nao um botao unico: o shell das threads nao tem credencial
Google; Drive e Sheets so existem como conectores MCP, chamados pela thread. O script faz tudo
que e deterministico (validar, hashear, montar payloads, comparar releituras, gerar a ficha,
comentar no PR) e **valida o que os conectores devolveram**. Stdlib apenas.

## Uso (uma entrega, 7 comandos)

`E=nexo-campaigns/tools/entrega/entregar_rodada.py`; recibos e ficha ficam em `$NEXO_ENTREGA_DIR` (padrao `./entregas/`, nao versionar).

1. `python3 $E abrir --frente CAMP-X --rodada r01 --relatorio RESULTADO.md [--anexo dados.csv] --resultado "…" --onde-parou "…" --proximo-teste "…" --destrava "…"`
   Valida que o arquivo abre (md/txt/json/csv/pdf/zip/tgz/png; vazio ou truncado para aqui), calcula sha256, cria o recibo e o `fila_id`.
2. Subir cada arquivo com `Google_Drive.create_file` na subpasta da frente em NEXO_dados (`18rbgY9RceajxxH0esKLLozlhw2Dsce7Q`; criar a subpasta se faltar, com `search_files` antes):
   `base64Content="sha256:<hash>:<caminho absoluto sob /home/user ou /mnt/project-files>"`, `disableConversionToGoogleType=true`, `contentMimeType` correto.
   **Sem `disableConversionToGoogleType` o Drive converte texto em Google Doc e o hash nunca bate.** Arquivos em /tmp nao sobem por referencia.
3. Baixar de volta: `Google_Drive.download_file_content(fileId)` (salva em /tmp/claude-tool-results/...). Conferir:
   `python3 $E drive-ok --recibo R --nome <drive_name> --file-id <id> --releitura <arquivo baixado>`
   Falha (hash diferente, nao abre) fica no recibo com o motivo, e o estado nao avanca. Repetir para anexos.
4. `python3 $E ficha --recibo R` gera `FICHA_<frente>_<rodada>.md` (com o link do relatorio); subir como no passo 2 e conferir com `drive-ok --nome FICHA_...`.
5. `python3 $E fila --recibo R` imprime o `appendCells` (aba FILA, gid 990450221, tipo `RESULTADO` como manda o §4, `campanha` = run_id `CAMP-X/rNN`, resumo ate 300 caracteres, 11 colunas; a `nota` e o JSON de passagem que o painel le: fila_id, run_key, owner, state, receipt). Antes, ler `FILA!B` das ultimas linhas e conferir que o id nao existe. Aplicar com `Google_Sheets.update_spreadsheet`.
6. Reler a linha (`get_values`), salvar o JSON e rodar `fila-ok --recibo R --releitura rd.json --linha N`. **N e o numero lido da planilha, nunca contado.** Compara as 11 colunas com o recibo (id, hash, links).
7. `python3 $E pr --recibo R` imprime o texto da campainha no formato do AGENTS §4 (`[CAMP-X/rNN] id-da-linha — frase + link`). So roda em `NA_FILA`. Pelo §4 as threads nao comentam direto: mande o texto ao coordenador como "PARA O PR" e registre o comentario com `pr-ok --url <url do comentario>`. `--postar` comenta via `gh` (so para quem tem essa permissao).

`status --recibo R` mostra estado, proximo passo, links e o motivo da ultima falha.

## Recibo de entrega (estados)

| Estado | Significa | Prova |
|---|---|---|
| PREPARADO | so existe local | recibo |
| NO_DRIVE | chegou **e abriu** | releitura do Drive com sha256 igual, para relatorio e ficha |
| NA_FILA | registrado | linha relida igual ao recibo, com numero lido |
| NOTIFICADO | campainha tocada | URL do comentario |

Revisao e aceite cientifico **nao** sao estados deste recibo; seguem na FILA (PARECER, DECISAO). Se o link nao abre, o recibo e a ficha dizem em que passo e por que parou.

## Ficha de frente

Uma pagina por frente e rodada: responsavel, ultimo resultado, onde parou, proximo teste, o que destrava, artefatos com hash e link, ids de FILA e PR, rodada anterior (`--anterior`). Fica no Drive ao lado do relatorio e e referenciada na linha da FILA. Cada rodada nova gera uma ficha nova (mais facil que editar no lugar; o conector so altera arquivos que ele mesmo criou).

## O que foi testado

- `python3 -m unittest discover -s tools/entrega/tests`: 18 testes (caminho feliz; PR antes do Drive/FILA recusado e `gh` nao chamado; releitura truncada para; hash errado na FILA para; numero de linha obrigatorio; pdf/json/zip/utf-8/csv que nao abrem; arquivo invalido nao cria recibo; sem repeticao de campainha).
- Ida e volta real no Drive (21/12/2026): upload por referencia com conversao desligada e download devolveram bytes identicos (sha256 igual); arquivo de teste enviado a lixeira.
- **Nao testado ao vivo:** o `appendCells` na FILA real (evitei sujar o estado oficial) e o comentario real no PR #1. O formato do `appendCells` segue o procedimento ja usado na Tower (`tower-escrita-leitura`).

## Integracao com o kit da Lumia (21/12)

- **Mesmo id de frente e rodada:** `rodada` deve ser `rNN`; o run_id `CAMP-<frente>/rNN` e a `campanha` da FILA, o texto do PR e a `pergunta` da trava.
- **Trava:** antes de rodar, `python3 $E chave CAMP-X/r01 <versao> <sha256 do manifesto de insumos>` (mesma formula do `remote_lease.py`, que vai junto nesta pasta, copia fiel do kit), depois `remote_lease.py claim/start`. Na entrega passe `abrir --run-key K --generation G`; ao conferir a FILA o script imprime o `finish` com o link do relatorio como recibo. A chave vai no JSON da `nota`, onde o painel de passagem a le.
- **Painel:** a linha RESULTADO gerada aparece em "entregas / encerrados" no `handoff.py` do kit (testado com a linha do recibo).
- **O que `drive-ok` prova:** o emissor releu o que subiu (chegou, abriu, hash igual). Isto NAO e o recibo do destinatario do `NEXO_COORD_34` (`inspect` com os bytes abertos sob a identidade dele) nem aceite cientifico.
- **Trava nas sessoes do Hedron:** o proxy da nuvem recusa `PUT` em contents, entao `remote_lease.py` nao escreve ali. `lease_git.py` usa a mesma maquina de estados e a mesma chave, mas grava por `git push` sem force na `nexo-coord-state` (push recusado = 409: nada gravado, releia). Testado em 21/12: claim, claim concorrente do outro dono recusado, start, e duas escritas simultaneas (uma recusada sem o retry; com 1 retry so no `claim` as duas passam). Uso: `python3 lease_git.py claim KEY HEDRON --ttl 3600` etc.
