# Pré-registro v3: robustez instrumental do limite de Hawking (CMB), 06/12/2026 19h50Z, ANTES de qualquer cálculo
Substitui a Parte 2 de PREREG_ROBUSTEZ_INSTRUMENTAL_20261204 (a Parte 1, reexecução de sementes novas, já foi feita em 04/12).
Desvio declarado: as simulações FFP10 não estão acessíveis (portal.nersc.gov/cfs/cmb/planck2020 e pla.esac.esa.int responderam 503 em 06/12 19h25Z). Usa-se proxy guiado por dados do próprio Planck PR3 (IRSA, acessível). Isso NÃO é FFP10 e o paper dirá "proxy", não "FFP10".

## Congelado (não alterar)
Detector: kernel.npz, training.npz, T=4,8262960915 (100º maior de 1999), estatística z=-(W m)/sd, N_side 128 RING, µK. Células: A=400 µK, σ∈{0,5°,1°,2°}. As 400 posições e os 400 fundos (sementes de injection_trials.npz) e o perfil-modelo de template_sigma_*.npz. Detecção global: max z > T. Recuperação localizada: argmax a menos de max(1°, 2σ) da fonte. Potência: ponto ≥80% com limite inferior Clopper-Pearson 95% (mesmo critério).

## Proxies de ruído e resíduos (dados)
N1: ruído = (HM1−HM2)/2 de SMICA PR3 (sinal de CMB cancela; variância = a do mapa cheio). N2: idem NILC. R1: resíduo de separação = SMICA − NILC (mapas cheios). Processamento: map2alm (lmax 300, sem iteração, I_STOKES, UNSEEN→0), multiplicar pelo feixe gaussiano de 2° FWHM (b_ℓ do feixe nativo de 5' desprezado, razão >0,98 em ℓ≤300, conferida), alm2map N_side 128 RING, ×1e6 (µK).
Realizações: cada proxy como está, sua negação e 22 rotações aleatórias (sementes 202612061900000+j) = 24 por proxy; injeção i usa a realização i mod 24 (mesma para todas as células). Uma só realização de ruído real por proxy: o número efetivo de realizações independentes é 1 (rotações e sinal trocado NÃO são independentes de verdade) e será declarado assim.

## Medidas
M1: rms e máximo de |z| de cada proxy sem sinal, comparados com T e com o rms de z nos céus gaussianos (training sd=1 por construção).
M2: recuperação (global e localizada) com z = bg + fonte + z_proxy, para cada proxy e célula, N=400; comparar com a linha de base recalculada sem proxy (deve reproduzir injection_trials.npz a 1e-8).
M3: janela exata: para as 100 primeiras posições, fonte gaussiana analítica (σ intrínseco) em N_side 512 → alm (lmax 300) → ×feixe 2°: (a) amostrada no pixel (como na pipeline); (b) × pixwin(N_side 128) (como se o mapa fosse média de pixels). Razão z_pico(b)/z_pico(a); mediana e mínimo. Conferir (a) contra o template (tolerância 5%).
M4: limite populacional: se M2 baixar a recuperação em σ=1° ou 2° em mais de 3 pontos percentuais, estimar λ95 por Eq. de afinamento independente (λ95 = −ln(0,05)/(f·ε), f=0,671) com a nova recuperação, e rotular como estimativa; NÃO refazer 600 céus sem ordem.

## Critério e regras
Robusto: em cada proxy, recuperação ponto de σ=1° e A=400 µK muda ≤3 pontos percentuais e o limite inferior CP permanece >80%; σ=2°: muda ≤3 pontos. Caso contrário, declarar perda de sensibilidade com os números. Sem recortar T, janela ou amostra depois de ver; qualquer mudança é EXPLORATÓRIA. Resultado negativo ou inconclusivo é preservado.
