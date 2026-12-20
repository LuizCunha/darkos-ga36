# DraStic Beta 6.5 | 20 de dezembro de 2026

Uma sessão de 463,260 s, sequência Estável, Rápido, Estável, Rápido. Houve também trocas de perfil e ganho. FN+Start direto e restauração de schedutil. 88 amostras a 1,2 GHz, máximo 59,13 °C sem limitação térmica.

O primeiro modo 1040x518 foi corrigido uma vez. Seguiram-se 93 leituras 956x518. As 92 estimativas válidas por sequência DRM ficaram entre 59,974 e 59,975 Hz. Mediana de 59,975 Hz nos dois modos como na Beta 6.4. Os zeros da inicialização não representam falha.

|Modo|Segundos de áudio|EPIPE|Por minuto|Apresentações/s|Fila abaixo de 735|
|---|---:|---:|---:|---:|---:|
|6.4 total|458,873|24|3,14|~59,57|sem registro|
|6.5 Estável|246,435|11|2,68|59,31|112/14594|
|6.5 Rápido|216,825|12|3,32|59,46|238/12880|

6.5 total 23 recuperações confirmadas, 2,98/min. Nenhuma falha de recuperação. Os 23 erros de disponibilidade acompanham o total de EPIPE e não foram somados novamente. Fila mediana nas amostras periódicas de 3888 e 2435 quadros de áudio, respectivamente. Não mede latência de ponta a ponta nem duração audível dos cortes. Em AUTO total apenas Estável foi medido, com 6 em 103,53 s (3,48/min), ante 13 em 212,09 s (3,68/min) na 6.4. Em AUTO baixo houve 0 em 61,34 s contra 2 em 89,19 s. CPU total teve 1 em 49,38 s contra 5 em 77,12 s. CPU baixo teve 4 em 32,18 s contra 5 em 50,52 s. Amostra curta e cenas não controladas. Preferência provisória por Estável. Repetir mesma cena e ganho em AUTO antes de concluir.

Executar report.py na pasta de coleta. metrics.json separa os contadores cumulativos PCM por modo. split usa os horários das recuperações e as mudanças de perfil, modo e ganho. Hz e queue contêm quantidade, mínimo, mediana e máximo. video contém duração, apresentações/s, mediana das janelas completas, quantidade e quantas abaixo de 55/s. Excluídos abertura, menu e janelas de vídeo mistas. Comparação com nds964-20261219 ponderada pela duração. Sem contagem de quadros únicos.

Leitura física sem escrita. debugfs e e2fsck -fn na cópia. Removidos permanentemente cópia ext4 de 2 GiB conferida por SHA256, script temporário e duplicata do analisador. Preservados logs locais e imagem Rufus. Windows livre 135499948032 antes e 135402676224 bytes depois. Ubuntu 39 GiB livres antes e depois.
