# RESULTADO BTS-RETRO r01 (18/12/2026), prereg sha256 c3680bef5ca0fa8d607a12a97a626a4b3469ffda63c838410f32395d56765efb
Amostra: n=384 (112 positivos, 272 negativos). Código retro.py, scores em bts_retro_scores.csv (hashes em SHA256SUMS).
| Escore | AUC | IC95% (bootstrap 2000) |
| S1 primário (sem termos ndet/história) | 0,692 | 0,636–0,750 |
| S2 completo | 0,706 | 0,647–0,760 |
| S3 = S1 sem termo "classe rara" do ALeRCE | 0,505 | 0,445–0,563 |
Critério primário (AUC>=0,60 e IC inferior>0,50): PASSA, formalmente.
Interpretação: todo o poder vem do termo classe_rara_lc (SLSN/TDE segundo o lc_classifier do ALeRCE). Sem ele a AUC é 0,505: discordância de classificadores, probabilidade baixa e "não estelar" NÃO discriminam exóticos de normais. O termo restante herda vazamento: o ALeRCE treina com rótulos TNS/BTS, e usou a curva completa (não o instantâneo de 30 d). Logo o escore ZTF é, na prática, "o ALeRCE acha que é SLSN/TDE"; vale como ranking, não como detecção independente.
Efeito prático: nenhum peso foi reajustado (prereg). Para v0.4 (exploratória): remover os termos sem poder (discordância, prob baixa) abre espaço para features instantâneas reais (taxa de subida, cor, amplitude, distância hospedeira). Obs.: os 56 SN IIn da amostra têm escore médio 2,5 (baixo): o escore pouco ajuda nos IIn/Ibn.
Escore Rubin: sem controle algum.
