# DS Beta 4 • quatro configurações • 15/12/2026

RetroArch confirma 1 a 4 threads, JIT 24 e descarte adaptativo. Médias de emulação em ciclos/s por configuração na ordem de 1 a 4.

- Sessões completas de durações distintas — 12,14 / 21,66 / 23,16 / 18,69.
- Janelas 31 a 83 inclusive, cerca de 106 segundos após o primeiro minuto — 10,37 / 37,59 / 21,54 / 13,21.

Três supera quatro nas duas comparações. A ordem entre duas e três depende do trecho. A sessão de três caiu para 12,93 no bloco final parcial. As cenas não foram sincronizadas. Manter duas como referência e comparar três com o mesmo save e percurso antes de trocar o padrão. Em três e quatro houve 162 e 173 recuperações por mil escritas ALSA, respectivamente. Isso não mede cortes audíveis.

Rodar compare.py na pasta com extracted/ga36-performance. Triplas indicam mínimo, média e máximo. steady usa as mesmas 53 janelas em todas as sessões. minute_means agrupa 30 janelas, com bloco final possivelmente parcial.

Leitura do cartão sem escrita. Logs preservados localmente. Cópia de 2 GiB verificada por SHA-256 e removida junto com temporários. C livre antes/depois em bytes 4465147904 / 4391497728. Ubuntu 795 GiB antes e depois.
