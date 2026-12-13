# dArkOS-GA36 v0.9 Beta 1 • panel2

Durante uma partida no RetroArch, Volume +/− ajusta o som. Para ajustar o brilho entre 5% e 100%, mantenha FN pressionado antes de usar Volume +/−. O ajuste também atua fora do jogo. O indicador desta versão é uma mensagem temporária com a porcentagem durante a partida. FN + Start continua saindo do jogo.

O serviço consulta BTN_MODE sem capturar o controle, lê o retorno do mixer ou o brilho aplicado e publica o último ajuste em RAM. Um monitor por partida envia SHOW_MSG por um canal privado de entrada padrão. Não há porta de rede. A leitura da bateria começa após cerca de oito segundos e se repete a cada 20 segundos. Em descarga há um aviso até 15% e outro até 5%, uma vez por faixa e partida. Se o jogo começar com carga crítica, só aparece o aviso crítico. O carregamento ou a recuperação para 20% rearmam os avisos. Não há desligamento automático novo.

## Verificação local

Passaram 4 testes de indicadores, 5 de teclas, 7 de áudio e as verificações de sessão e perfis de 60 Hz. Simulação com processo separado confirmou mensagem crítica a 4% e término após fechamento do canal. RetroArch ARM 1.20.0 sob QEMU respondeu a VERSION no mesmo canal usado por SHOW_MSG. O ensaio inicial atingiu o limite de tempo e houve falha do processo emulado ao encerrar. A repetição com 180 quadros sintéticos terminou normalmente com entrada null e udev. Sem saída física de vídeo ou áudio, não valida a exibição, latência ou fluidez no console.

Montagem no Ubuntu com destino novo em disco local, usando a base pessoal verificada da v0.8 Beta 2. Não distribuir a imagem com BIOS.

    python3 board/ga36/image/build-beta09.py /home/lcunha/ga36-build/beta09-20261213/base.img beta09.img

Arquivos relidos, atalhos preservados, e2fsck -fn e fsck.vfat -n aprovados. O script temporário de execução foi reutilizado durante a montagem e terminou com erro de sintaxe após a verificação completa pelo montador. SHA-256 dos 4 GiB confirmado independentemente no Windows e registrado em SHA256SUMS. Base confirmada no Ubuntu pelo hash anterior.

## Limpeza e teste físico pendente

Windows com 34,66 GiB livres antes e 34,36 GiB depois. Ubuntu com 799 e 798 GiB livres, respectivamente. Base esparsa de 1,2 GiB preservada para reconstrução. Cópia Windows antiga removida com cleanup-ga36.ps1 após verificar os dois hashes. Temporários de testes e partições removidos. Cartão não acessado.

Testar volume, brilho independente, FN + Start, retorno ao menu e abertura de outra partida. Comparar som e fluidez no SNES e PSX. Observar aviso de carga baixa somente quando ocorrer naturalmente.
