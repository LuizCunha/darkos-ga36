# Beta 3 R2 • tela única e notificações

A análise da Beta 3 no cartão mostrou espera de até 180 ms antes de ler o ajuste. Houve 40 eventos de brilho. A atualização por inotify registrada no commit 5e08cae passa a integrar a imagem R2. A fila de mensagens do RetroArch e o tempo de renderização ainda precisam de teste físico.

O arquivo summary.json resume a execução anterior com DESEMPENHO.txt ativo. A taxa representa solicitações de apresentação por segundo, incluindo quadros repetidos. DS com JIT, um núcleo de renderização, duas telas, 41,21 solicitações/s e 694 recuperações ALSA em 233 s. NES com 59,91 e zero recuperações. SNES com 56,91 e sem coleta PCM. Não há prova de uma causa única.

A candidata usa duas threads para rasterização, resolução nativa, sem marcação de borda e mantém frameskip 1. Quick switch inicia na tela superior. R3 alterna as telas, analógico direito move a caneta e R2 toca. O modo 4:3 permite preencher o painel. Teste sintético ARM com RetroArch e os arquivos finais confirmou 256 × 192 e JIT, em NDS e ZIP. Ainda falta testar velocidade, botão R3 e latência no GA36. Repetir o mesmo trecho com o mesmo marcador de desempenho.

A montagem usa o comando da Beta 3 com --beta3 e a base preservada da Beta 2. Verificações ext4, FAT32 e SHA-256 concluídas. Somente leitura do cartão. Removidas a cópia ext4 temporária de 2 GiB, a imagem Windows substituída após validação dos hashes e os auxiliares. Logs brutos locais. C livre de 31,35 para 29,60 GiB e Ubuntu 795 GiB antes e depois.
