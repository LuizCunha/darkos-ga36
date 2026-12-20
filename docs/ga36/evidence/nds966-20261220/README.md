# DraStic Beta 6.6 | 20 de dezembro de 2026

Uma sessão de 585,412 s com AUTO, ganho total e ajuste adaptativo. Troca para Rápido em 356735 ms de atividade do sistema. Saída FN+Start direta e restauração de schedutil. 111 amostras a 1,2 GHz, máximo 63,828 °C e nenhuma retenção térmica.

|Versão e modo|Segundos PCM|EPIPE|Por minuto|Fila abaixo de 735|Apresentações/s|
|---|---:|---:|---:|---:|---:|
|6.5 Estável|246,435|11|2,68|0,77%|59,31|
|6.6 Estável|271,814|10|2,21|0,35%|59,54|
|6.5 Rápido|216,825|12|3,32|1,85%|59,46|
|6.6 Rápido|313,598|25|4,78|1,59%|59,45|

6.5 teve 23 em 463,260 s (2,98/min), com perfis e ganhos mistos. Em AUTO total teve apenas Estável, 6 em 103,53 s. 6.6 teve 35 em 585,412 s (3,59/min). Os 34 resgates na consulta e o único na escrita explicam os 35 eventos, com um reenvio bem-sucedido. Zero erros finais ou escritas parciais. Não há medida de cortes audíveis. A recuperação antecipada mudou o ponto de detecção. Evitar inferência causal entre versões.

As 25 recuperações no Rápido e 8 das 10 no Estável tinham última leitura de fila abaixo de 735 quadros. Medianas periódicas 3995,5 e 2038 quadros para Estável e Rápido. Seis eventos no primeiro minuto do Estável e um durante as trocas de layout. De 144452 até 356735 ms (duas telas contínuas), 3 em 212,283 s, 0,85/min, contra 25 em 313,598 s no Rápido. Cenas não controladas. Recomenda-se Estável padrão. Investigar as pausas de aproximadamente 52 ms no Rápido.

Após uma reaplicação inicial, 118 leituras 956x518. 117 estimativas válidas de frequência DRM, 54 no Estável (59,974 a 59,975) e 63 no Rápido (59,975). Dois zeros iniciais sem intervalo válido. A taxa do painel difere das apresentações e dos quadros únicos.

Rodar report.py na pasta da coleta. metrics.json usa diferenças de contadores PCM e agrupa resgates por instante. Hz e queue contêm contagem, mínimo, mediana, máximo. video contém duração, apresentações/s, mediana de intervalos completos, quantidade e quantos abaixo de 55/s. Exclui abertura, menu e janelas de transição. Referência nds965-20261220.

Leitura física sem escrita. debugfs e e2fsck -fn na cópia local. Removidos permanentemente cópia ext4 de 2 GiB conferida por SHA256, script temporário e duplicata do analisador. Preservados logs locais e imagem Rufus. Windows livre 134347821056 antes e 134267170816 bytes depois. Ubuntu 39 GiB livres antes e depois.
