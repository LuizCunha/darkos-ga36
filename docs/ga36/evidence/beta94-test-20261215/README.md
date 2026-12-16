# Beta 4 panel2 • teste DS de 15/12/2026

Uma sessão de 996,03 s, DeSmuME2015 JIT 24, duas threads de rasterização e descarte adaptativo. Painel medido em 59,98 Hz. Média das 491 janelas de aproximadamente dois segundos em 21,66 ciclos de emulação/s e 20,71 buffers novos/s. Mediana de 16,4 ciclos/s. Primeiras 30 janelas em 38,06 ciclos/s, demais em 20,60. As cenas podem variar. As solicitações de apresentação da Beta 3 não medem ciclos de emulação.

Em 370 janelas nenhum quadro foi descartado. Descarte total de 4,44%, insuficiente para manter a velocidade. O áudio registrou 3911 chamadas de recuperação EPIPE, sem falhas de recuperação. CPU a 1200 MHz, pico de 65,61 °C e retorno ao schedutil confirmado. Sem evidência de limitação térmica. O custo de sincronização entre threads continua como hipótese.

Próximo teste com o mesmo save e percurso de três minutos, primeiro no padrão e depois com NDS-1.TXT na raiz EASYROMS. Manter JIT e demais marcadores. Comparar mediana, áudio e buffers por segundo.

Executar b94stats.py a partir da pasta com extracted/ga36-performance deste teste. Triplas representam mínimo, média e máximo. Registros brutos preservados localmente. Leitura física exclusiva em modo leitura. Cópia de 2 GiB removida após conferência SHA-256. Espaço livre C antes/depois 4,54/4,45 GB, Ubuntu 795 GiB em ambos. Removidos scripts temporários de coleta, analisador preservado aqui.
