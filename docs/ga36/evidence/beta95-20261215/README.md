# Beta 5 panel2 • DS experimental

Imagem pessoal com BIOS fora do Git. Compilar com build-nds94.sh em pasta limpa com ds já clonado no commit 422b688. Executar tests/bench94.sh com a pasta absoluta de compilação. Executar python3 board/ga36/image/build95.py BASE_BETA4.img NUCLEO.so DESTINO.img.xz no Ubuntu. Preservar a Beta 4 como dependência de montagem.

Teste C++ aprovado. Oito execuções no RetroArch ARM via QEMU com ROM sintética e 600 ciclos por perfil. Quatro contagens de threads, três descartes fixos e JIT 12 sem descarte. O descarte reduziu os desenhos sem acelerar significativamente a ROM sintética. O perfil automático pode reduzir a fluidez sem recuperar velocidade. JIT 24 e duas threads continuam padrão. O frontend seleciona GPU3D_SWRAST. Aceleração Mali e mudanças no JIT permanecem em investigação. O [porte ARM32](https://github.com/sapphicdisaster/drastic32_r36s/blob/master/nds/README.md) depende de bibliotecas personalizadas e de versão específica do DraStic. Compatibilidade com GA36 não validada. DraStic não incluído.

Após guardar jogos e saves e gravar, iniciar para expandir, desligar e repor arquivos. Criar DESEMPENHO.txt e NDS-3.TXT em EASYROMS. Repetir o mesmo percurso de três minutos, primeiro no automático e depois com NDS-SKIP2.TXT. Para comparar sem descarte usar NDS-FULL.TXT, com prioridade sobre os demais. Um único marcador NDS-SKIP1.TXT a NDS-SKIP3.TXT fixa quantos quadros omitir após cada desenho. Sair normalmente entre partidas.

Verificados ext4, FAT, arquivos internos, expansão XZ em memória e SHA-256 no Windows. Sem acesso ao cartão. Removidos 85 objetos, teste compilado e scripts temporários. Logs e núcleo preservados. C livre de 4,06 para 3,53 GB e Ubuntu 795 GiB antes e depois.
