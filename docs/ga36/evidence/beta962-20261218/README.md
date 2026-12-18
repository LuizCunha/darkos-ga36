# GA36 panel2 • v0.9 Beta 6.2

Imagem pessoal de 4 GiB. Sem acesso ao cartão. Entradas curtas e temas distintos no XML do EmulationStation. DraStic vem primeiro por seu desempenho observado, continua experimental até validação visual e dos saves. DeSmuME permanece disponível. Ambos usam nds. DraStic requer .nds descompactado.

## Controles e teste

Manter FN e tocar R1 uma vez por perfil. A escolha persiste em config/ga36-video no diretório do DraStic. SUAVE usa interpolação linear. INTEIRO usa escala inteira com possíveis margens. ORIGINAL usa vizinho mais próximo. LINHAS tenta reconstruir padrões repetidos de linhas horizontais e verticais quase pretas em texturas de jogo 256x192 de 32 bits compatíveis. Pode alterar detalhes intencionais e não corrige artefatos introduzidos depois do envio da textura. L2 muda o modo de tela, R3 troca as telas e FN + Start sai.

Usar o mesmo trecho e modo de tela por 30 s em cada perfil, depois testar L2 e R3. Sem marcador adicional. Contadores de apresentação SDL e correções em ~/.local/state/ga36-drastic. Registrar se há listras e se mudam ao trocar de perfil. Apresentações SDL não medem ciclos emulados. Dados de cada perfil e dimensão usam relógio monotônico.

## Construção e evidências

Compilar drastic-sdl.c com arm-linux-gnueabihf-gcc -O2 -Wall -Werror -shared -fPIC e -ldl para release.so. Não definir GA36_PROBE na imagem. Invocar python3 board/ga36/image/build962.py BASE.img DIRETORIO_DA_BIBLIOTECA SAIDA.img. Para refazer a montagem será preciso recuperar a Beta 6.1 de SHA-256 b98a27ffeb9722abb9f076628f3a490a0c89f83fdc8d654d06cc322809017fb3. Conferir com gaming/tests/check-beta96.sh e SHA256SUMS.

Testes do detector com gcc -Wall -Werror -O2 -ffunction-sections -Wl,--gc-sections tests/test-video962.c -ldl. Passaram os casos horizontais, verticais, isolados, preservação da origem e combinação de saída. ARM QEMU com vídeo simulado e áudio nulo, ROM sintética, GA36_PROBE, troca de perfis, dimensões e saída por comando injetado. Formato de textura 0x16362004 e passo 1024. A biblioteca final sem injeção iniciou em LINHAS conforme seleção salva e foi encerrada por limite de cinco segundos. Nenhum benchmark físico nesta etapa. FAT32, ext4, XML, links, dependências e hashes verificados.

Limpeza direta sem Lixeira da Beta 6.1 após dupla verificação, cópia ext4, bibliotecas temporárias, ROM de teste e auxiliares. Preservados logs locais e biblioteca de produção. Windows de 109,32 a 107,23 GB livres, Ubuntu com 39 GiB antes e depois. A exclusão dentro do WSL não garante retração imediata do VHDX.
