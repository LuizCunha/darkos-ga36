# Beta 6.4 — DraStic, painel e ganho

Uma sessão de 458,9 s. Ordem real AUTO100, AUTO50, CPU50, CPU100, CPU50, CPU100, AUTO100. FN+Start direto e restauração de schedutil. 88 amostras a 1200000 kHz, máximo 61,884 °C sem thermal_hold.

Primeira leitura 1040x518, reaplicação única bem-sucedida. Depois 92 leituras 956x518. Todas as 91 medições válidas da sequência DRM foram 59,975 Hz (42, 13, 17 e 19 respectivamente por combinação A/B/C/D). Os dois primeiros zeros representam inicialização da medida. Não inferir quadros únicos.

|Perfil e ganho|Segundos vídeo|Apresentações/s|Segundos áudio|EPIPE|EPIPE/min|EPIPE sem novos picos no intervalo|
|---|---:|---:|---:|---:|---:|---:|
|AUTO total|216,56|59,53|212,09|13|3,68|12|
|AUTO baixo|64,30|59,80|61,71|1|0,97|1|
|CPU baixo|82,00|59,59|83,25|5|3,60|1|
|CPU total|87,85|59,48|91,82|5|3,27|1|

ALSA estéreo S16, limiar 4096 aceito. 24 recuperações err=-32 rc=0, zero escritas parciais ou acima de 50 ms. Três intervalos acima de 70 ms. 15 interrupções em intervalos sem novas amostras perto da saturação antes do ganho. Sem informação espectral. Ganho total aprovado subjetivamente. Priorizar AUTO total e comparar limiar de início e ocupação do buffer. Cenas, layouts e durações diferentes impedem concluir vantagem causal.

Executar report.py na pasta local com logs/ga36-drastic. metrics.json agrupa retornos ao mesmo perfil. Hz indica contagem, mínimo, mediana, máximo. video indica segundos, taxa ponderada, mediana de janelas de 1,9 a 2,3 s, número de janelas e quantas abaixo de 55/s. compare segue colunas de vídeo, EPIPE/min e EPIPE sem picos. pcm usa diferenças cumulativas. Excluídas janelas mistas da comparação (10,005 s de áudio sem EPIPE).

Cartão aberto só para leitura. debugfs e e2fsck -fn na cópia. Remoção permanente de cópia ext4 de 2 GiB verificada por SHA256, leitor temporário e duplicata do analisador. Logs e imagem Rufus preservados. Windows livre 137539473408 antes e 137473486848 bytes depois. Ubuntu 39 GiB livres antes e depois.
