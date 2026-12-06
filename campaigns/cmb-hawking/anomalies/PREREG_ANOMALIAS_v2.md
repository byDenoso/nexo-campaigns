# Pré-registro: bateria de grandes anomalias angulares (v2 do paper CMB), 2026-12-04
Escrito e com hash ANTES de calcular qualquer estatística dos mapas Planck. Aprovado: rota "rodar tudo na nuvem" (Dener, 04/12/2026).

## Pergunta
Quais grandes anomalias angulares clássicas do CMB sobrevivem à calibração pela família defensável, em estimadores literais de definição pública, nos quatro mapas Planck PR3?

## Dados e nulos
- Mapas: Planck PR3 SMICA, Commander, NILC, SEVEM (COM_CMB_IQU *_2048_R3.00_full, coluna I, K_CMB→µK), campos completos (sem máscara).
- alm de ℓ≤100 por anafast (NSIDE 2048); desconvolução do feixe gaussiano de 5′ FWHM; ℓ=0,1 removidos nas estatísticas; sem feixe adicional.
- Nulos: 100.000 céus gaussianos isotrópicos amostrados direto em alm (ℓ≤100), espectro fiducial = arquivo Planck minimum-theory TT do pacote, sem ruído e sem resíduos de separação (declarado).
- Sementes: nulos 20261204500000+i (i=0..99999) por blocos.

## Família (7 estatísticas, direção da cauda fixada aqui)
1. Q2: D_2 = 6 C_2/2π; cauda inferior (quadrupolo baixo).
2. ALIN: |cos| entre os eixos de máxima dispersão de momento angular de ℓ=2 e ℓ=3; cauda superior.
3. PAR: R(28)=média(D_ℓ, ℓ par)/média(D_ℓ, ℓ ímpar), ℓ=2…28; cauda inferior.
4. S12: S_1/2 = ∫_{-1}^{1/2}[C(θ)]² d cosθ, C(θ) de Ĉ_ℓ, ℓ=2…100, céu completo; cauda inferior.
5. VAR16: variância dos pixels de mapa NSIDE16 sintetizado de alm suavizado por 640′ FWHM (ℓ≤47), ℓ=0,1 removidos; cauda inferior.
6. HEMI: máx. sobre 3072 eixos (centros de pixel NSIDE16) de |σ²₊−σ²₋|/(σ²₊+σ²₋) no mesmo mapa da VAR16 (hemisférios por produto escalar); cauda superior.
7. COLD: mínimo, sobre pixels NSIDE64, do mapa filtrado com W_ℓ = x e^{-x/2}, x=ℓ(ℓ+1)R², R=5° (ℓ≤100, ℓ=0,1 removidos), normalizado para pico 1; cauda inferior (mancha fria global).

## Calibração
- p_k = (n_{≥}+1)/(N+1) por estatística e mapa, cauda fixada acima, N=100.000.
- Estatística da família: p_min = min_k p_k. p da família (global) = fração de nulos (cada nulo com seus p_k calculados contra os demais) com p_min ≤ p_min observado, mais regra (k+1)/(N+1).
- Corte: 0,0027 para a família, como na bateria anterior. Reportar também p_k por estatística, k, N, resolução 1/(N+1).
- Cinco mapas = mesmo céu: p não se multiplicam; reportar a faixa entre mapas.
- Controle de implementação: D_2 e ALIN dos dados contra valores publicados de Planck 2018 VII/Copi (ordem de grandeza), e momentos dos nulos contra expectativa analítica (E[Ĉ_ℓ]=C_ℓ).

## Fora de escopo
Estimadores de céu cortado (pseudo-C_ℓ com máscara), QML, FFP10, ruído, resíduos de componentes, mapas PR4. Mudança de cauda, ℓ_max ou R após ver os dados é rotulada EXPLORATÓRIA.
