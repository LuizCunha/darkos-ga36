# DraStic Beta 6.3 panel2 — teste dos cinco perfis

Uma sessão, saída FN+Start direta, retorno a schedutil. Partição Linux copiada somente para leitura, debugfs e e2fsck -fn na cópia. Executar report.py na pasta local da coleta com logs/ga36-drastic. metrics.json soma apresentações/tempo por perfil e tamanho. Medianas e mínimos usam janelas de 1,9 a 2,3 s. Menu e abertura excluídos. Os perfis tiveram cenas e durações distintas.

Duas telas: AUTO 54,87/s em 226,15 s e CPU 54,82/s em 126,37 s. PAR 55,03, IMPAR 54,58 e ORIGINAL 55,09. Uma tela: CPU 55,10/s em 246,76 s e AUTO 53,99 em 14,23 s no início. Usuário aprovou AUTO e CPU. Nenhuma reconstrução automática de colunas. Amostra inicial ARGB8888 pitch 1024 com alfa zero em 391/774 e 774/774 amostras pares e ímpares. Ambos os perfis tornam pixels opacos. Hipótese de alfa a testar isoladamente. Bordas escuras amostradas não distinguem todos os perfis.

KMS state 1 indica aceitação inicial do modo 30 MHz / (956 × 518), nominal 60,58 Hz. A mediana de 55,14 apresentações/s coincide aproximadamente com 30 MHz / (1040 × 518). Sem prova de permanência do modo nem de quadros únicos. Medir eventos de atualização e modo ativo após inicialização e troca de telas. 134 amostras a 1200000 kHz, máximo 66,582 °C, sem retenção térmica.

ALSA síncrono 44100 Hz, buffer 8192, período 2048. Sem xrun ou underrun explícito. Cortes ocasionais relatados em possíveis graves. Sem captura sonora ou marca temporal para correlação. Repetir trecho com volume menor e comparar fones e alto-falante. Medir atrasos de escrita e recuperações ALSA.

Limpeza permanente após SHA256 da cópia de 2 GiB. Removidos cópia, script de leitura e duplicata do analisador. Logs e imagem Rufus preservados. C livre 138200158208 antes e 138123149312 bytes depois. Ubuntu 39 GiB livres antes e depois.
