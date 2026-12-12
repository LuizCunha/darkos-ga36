# Vídeo do SNES com o núcleo 2005

A imagem preserva kernel, painel, perfis A do GBA e do SNES e RetroArch. A única mudança funcional é a coleta ampliada para o SNES com DESEMPENHO.txt. Sem esse arquivo o launcher usa diretamente o núcleo original. Não há alteração de temporização.

Usar compile-snes.py, test-pipeline.sh, check-egl.sh e build-pipeline.py no ambiente de laboratório com os caminhos indicados e o destino de imagem livre. O teste ARM executou 90 quadros sintéticos com o núcleo real e drivers nulos. Os testes EGL e DRM usam simulação. A montagem incremental conferiu o prefixo de boot, perfis, binários e partições. O pacote inclui as duas bibliotecas específicas via build-pipeline.py. A montagem genérica sem essas bibliotecas mantém a coleta anterior.

Manter DESEMPENHO.txt e testar dois minutos de rolagem no mesmo jogo do SNES. Sair com FN + Start e desligar pelo menu. Comparar em flips.json as taxas calculadas por (count - 1) / (span_ns / 1e9) para frames, egl, requests e completions. Descontar conceitualmente os quadros repetidos (duplicates). As janelas têm início e fim próprios. swap_ns acumula o tempo em EGL e swap_ge16ms conta chamadas de pelo menos 16 ms. pending_at_swap_end é uma aproximação por contagens, não prova descarte. Os resultados físicos seguem pendentes.

A imagem substituída foi removida no Windows e no Ubuntu após verificação. Partições intermediárias e ROM sintética removidas. Nenhum acesso ao cartão.
