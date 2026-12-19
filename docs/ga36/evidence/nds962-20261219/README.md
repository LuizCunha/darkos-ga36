# DraStic Beta 6.2 • teste de 19/12/2026

Uma sessão, SUAVE por 154,50 s a 54,82 apresentações SDL/s e INTEIRO por 67,77 s a 55,01. Listras verticais persistentes e piora audível nos dois segundo o usuário. ORIGINAL e LINHAS não foram testados. Os zeros de correção não avaliam o detector. INTEIRO ficou salvo (1). FN + Start direto registrado e janela do ES recriada. ALSA a 44100 Hz com buffer 8192 e período 2048, sem contagem de cortes. 43 amostras a 1200 MHz, pico de 51,52 °C. Os contadores de vídeo não medem a qualidade do áudio.

Rodar report.py na pasta com logs/ga36-drastic. Cada vetor indica segundos, apresentações/s ponderadas pelo tempo, mediana das taxas e linhas corrigidas. Recomenda-se comparar ORIGINAL e LINHAS no mesmo trecho e observar se as listras acompanham o jogo ou a tela. Para isolar a regressão sonora, comparar posteriormente com o caminho SDL da 6.1 sem as chamadas adicionais por quadro.

Leitura física sem escrita, ext4 verificado em cópia. Registros preservados localmente. Cópia de 2 GiB e temporários eliminados diretamente. Windows livre antes/depois em bytes 139527938048 / 139455815680, Ubuntu 39 GiB.
