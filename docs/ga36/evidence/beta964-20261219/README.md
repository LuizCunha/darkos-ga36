# Beta 6.4 panel2 | Nintendo DS

Imagem pessoal derivada da 6.3. Compilar drastic-sdl.c ds-kms.c ds-audio.c juntos com arm-linux-gnueabihf-gcc -O3 -mfpu=neon -Wall -Werror -shared -fPIC, includes DRM e libdrm do alvo (-l:libdrm.so.2 -ldl), saída release.so. build964.py recebe imagem verificada anterior, pasta da biblioteca e imagem de saída.

AUTO padrão preserva opacidade e detecção, CPU mantém textura alternativa. FN + R1 troca e salva. Removidas as leituras gráficas periódicas. Solicitar modo de 60 Hz no panel2 e medir via sequência DRM a cada cinco segundos. Zero sem intervalo válido ou consulta indisponível. Até três reaplicações se voltar ao modo original em jogo. DS-55.TXT desativa a troca.

Áudio S16LE estéreo com buffer 8192 e período 2048 recebe limiar de partida 4096 (experimental, pode aumentar latência). DS-AUDIO.TXT mantém início anterior. FN + L1 alterna ganho de sinal 100/50% na sessão. Comparar mesma passagem. Contadores cumulativos de escritas parciais, EPIPE, recuperações, erros, amostras próximas do limite antes da redução, escritas acima de 50 ms e intervalos acima de 70 ms. Sem gravação de áudio. O ganho não repara distorção já presente no sinal.

Testes pixels963, test-video962, ds964 com DRM simulado aprovados. QEMU ARM com ROM sintética, SDL dummy/software e ALSA null, controle simulado via GA36_PROBE, 3D paralelo desligado só no teste. Limiar aceito, alternância de ganho e perfis, layouts e saída direta registrados. Medição física, fluidez, áudio e atalhos pendentes no aparelho. Verificados ext4, FAT32, hash, check-beta96.sh e dependências ARM.

Sem acesso ao cartão. Após dupla conferência SHA256 pelo cleanup-ga36.ps1, excluída permanentemente a imagem 6.3. Removidos cópia Linux, bibliotecas e DraStic extraídos, executáveis de teste, ROM sintética e configuração de áudio temporária. Preservados imagem 6.4, release.so e probe.log. C livre 138151600128 antes e 137567268864 bytes depois. Ubuntu 39 GiB livres antes e depois.
