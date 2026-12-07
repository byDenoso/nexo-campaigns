# Pré-registro dos eixos novos da v2 (CAMB Next), 06/12/2026, antes de rodar

Ambiente: nexo_paper (CAMB 1.6.6 sdist sha 9856202a…516f + patch 0001 sha 71b4b045…3ff4 + camb-next 0.3.1.dev1 sha b15c978b…a2e1). CLASS 3.4.5 (pip classy).

## E3 [X-rival] CAMB × CLASS, três cosmologias
Cosmologias (H0, ombh2, omch2, As, ns, tau fixos como Planck 2018; mnu=0,06; YHe=0,245): (a) ΛCDM plano; (b) CPL w0=-0,9, wa=0,1 (CLASS: fluido PPF, Omega_Lambda=0); (c) curvatura Ωk=-0,01 (fechado fraco). halofit nos dois; lmax=2500; precisão padrão nos dois.
Observáveis: TT, EE, TE lenteados, r_drag, rs* não entram (definição difere).
Critério, fixado antes: máximo relativo em ℓ=30–2500 de TT ≤ 0,3% e EE ≤ 0,5%; TE comparado como ΔC/sqrt(TT·EE) ≤ 0,5%; |Δr_drag|/r_drag ≤ 0,05%. Passa se as três cosmologias cumprem; qualquer falha é resultado e entra no texto com o número. Pode dar os dois desfechos (CLASS pip não afinado pode estourar).
Variantes: 1.

## E4 [X-regime] Junção de redshifts (guarda)
Pergunta: com a lista de redshifts de P(k) além de 256 nós, o CAMB 1.6.6 sem o patch acessa índice fora dos limites? Método: compilar o sdist com -fcheck=bounds, com e sem o patch, pedir 256+50 redshifts não lineares.
Critério: sem patch, violação de limites reportada; com patch, nenhuma, e P(k) idêntico bit a bit nos casos ≤ 255 nós. Dois desfechos possíveis. Variantes: 1.

## E5 [X-sintonia] Cache por hash
Pergunta: a chave muda quando e só quando a configuração efetiva muda? Método: 12 perturbações isoladas (YHe, N_eff, halofit, accuracy_boost, lens_accuracy, recombinação, lmax, H0, As, mnu, WantTensors, kmax) mais 3 repetições idênticas. Critério: 12/12 chaves distintas, 3/3 idênticas; hit devolve arrays idênticos bit a bit. Dois desfechos possíveis.

## Já medidos (reprodução, não exploração [V])
78 testes (esta sessão: 78 passam, 2 pulados em 60,5 s); CAMB patched × wheel pip: P(k) bit a bit, TT 1,5e-14 (infra_nuvem/v1_2/README.md).
