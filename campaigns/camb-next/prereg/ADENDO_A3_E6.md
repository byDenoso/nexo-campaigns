# Adendo A3 (22h12Z, 06/12/2026): E6 fixado antes de rodar
Custo da rota geométrica do camb-next (geometry_acceleration true × false), lcdm_geometry.json, perfil nexo-3, 1 thread (OMP_NUM_THREADS=1), nexo_paper, 4 vCPU Xeon 2,1 GHz.
Casos: 6 redshifts e 3000 redshifts (z de 0 a 10, linear). 15 pares, ordem alternada, tempo de parede de run() incluindo construção e coleta; descartado 1 par de aquecimento.
Reporte: mediana dos dois, razão pareada (mediana das razões), dispersão (IQR); arrays H_z, D_C, D_A, D_L idênticos bit a bit. Razão ≤1,05 é declarada "sem ganho".
