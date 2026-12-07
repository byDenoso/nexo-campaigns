# Adendo A2 (21h58Z, 06/12/2026): E5 substituído por E5b

E5 original (spec_cache v1.1 da infra) foi rodado: 15/15 chaves distintas e estáveis entre processos (PASS na parte da chave), mas o teste de acerto FALHOU: o arquivo gravado não contém o campo `sha` que a leitura exige; toda leitura é tratada como corrompida e recalculada (acertos 0/2; arquivo `.corrompido` criado). Achado sobre a infra, não sobre o camb-next; não entra no paper. Reportado à coordenação.

E5b (fixado antes de rodar), cache do camb-next (`SolverCache`, camada de fundo), experimento examples/lcdm_background.json:
- Devem MUDAR a chave (miss): H0, ombh2, omch2, mnu, tau, dark_energy w0/wa, accuracy.AccuracyBoost, sampling.accurate_massive_neutrino_transfers não se aplica ao fundo (excluído).
- Devem PRESERVAR a chave (hit, arrays idênticos bit a bit onde coincidem): lista de redshifts de saída, primordial As/ns, halofit.
- Critério: todas as previsões corretas; qualquer discordância é resultado. Pode dar os dois desfechos.
