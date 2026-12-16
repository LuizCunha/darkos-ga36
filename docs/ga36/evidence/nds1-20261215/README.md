# DS na Beta 4 • 15/12/2026

O log confirma 1 thread contra 2 anteriores, JIT 24 e descarte adaptativo nos dois casos. Média de 12,14 contra 21,66 ciclos/s e mediana de 10,5 contra 16,4. Após as primeiras 30 janelas de cerca de 2 s, médias de 10,79 contra 20,60. Durações e cenas diferentes limitam a atribuição causal. Entre os blocos 6 e 9, ambos mais estáveis, as médias ficaram entre 10,54 e 10,99 contra 16,53 a 16,64.

Embora as recuperações ALSA por minuto tenham caído de 235,6 para 165,74, por mil escritas subiram de 182 para 228. Não inferir melhora audível. Manter duas threads como referência e comparar três no mesmo percurso.

Executar compare.py na pasta com extracted/ga36-performance. Triplas são mínimo, média e máximo. minute_means agrupa 30 janelas com último bloco possivelmente parcial. Leitura sem escrita no cartão. Logs locais preservados, cópia de 2 GiB verificada por SHA-256 e removida com scripts temporários. C livre antes/depois em bytes 4508925952 / 4438974464. Ubuntu 795 GiB antes e depois.
