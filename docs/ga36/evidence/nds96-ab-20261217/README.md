# Nintendo DS • testes físicos da Beta 6

A sequência monotônica do journal mostra DeSmuME primeiro, perfil ativo de 99,15 a 258,80 s, retorno 0. DraStic iniciou a 264,96 s. Sem registro FN + Start antes do reinício relatado. O log tem 429 bytes nulos e pode ter perdido a cauda. O kernel registrou recuperação do ext4 e o journal foi substituído após encerramento irregular. e2fsck -fn na cópia passou. Não houve escrita no cartão.

Executar analyze.py na pasta com extracted. As primeiras 30 janelas de aproximadamente 2 segundos foram excluídas da comparação de 45 janelas. DraStic teve 55,13 apresentações SDL/s, DeSmuME 13,69 ciclos/s sem descarte. São métricas diferentes e as cenas não estão sincronizadas. Médias globais 54,98 e 18,58, respectivamente. No DeSmuME, ms_per_tick representa tempo de execução, CPU da thread principal, chamadas de rasterização e vídeo, nesta ordem. Os tempos se sobrepõem. Em trecho comparável foram 70,01 / 66,79 / 7,15 / 1,85 ms. 502 recuperações ALSA no DeSmuME. DraStic negociou 44100 Hz, sem contador de recuperações equivalente.

DraStic iniciou o jogo na orientação 3 e escala 2. Sem captura de vídeo, a causa das listras é indeterminada. A ausência do evento de saída não comprova que o jogador deixou de pressionar os botões. Cópia de 2 GiB verificada e removida permanentemente. Logs preservados localmente.
