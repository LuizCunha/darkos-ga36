# dArkOS-GA36 v0.9 Beta 2 • panel2

Imagem privada com BIOS. O SHA-256 está em SHA256SUMS. A montagem usa uma imagem regular da Beta 1, com hash obrigatório, e um destino novo em disco local.

    python3 board/ga36/image/build-beta09.py --energy /home/lcunha/ga36-build/beta09b2-20261213/base.img beta2.img

## Uso

FN + Volume altera um nível físico de cada vez, de 1 a 10. Volume sem FN continua controlando o mixer. FN + Start sai do jogo.

Em descarga, o monitor usa a faixa mais urgente atingida em 20%, 15%, 10% ou 5%. A carga exibida é a do controlador. A conexão em estado Charging ou a recuperação a 25% rearma as faixas. O monitor reinicia por partida e o menu reavalia ao voltar de um jogo observado pelo coletor. Uma queda direta de 11 para 6% dispara a faixa de 10%. Os avisos no RetroArch são enviados quatro vezes com intervalo mínimo de 2,5 s. As teclas têm prioridade. O menu usa uma faixa por aproximadamente 12 s, além do aviso nativo de 15%. A biblioteca é carregada somente no processo do ES. O diário registra disparos, submissões e falhas de escrita detectadas no canal. É necessária confirmação visual no aparelho.

## Coleta e calibração

O serviço ga36-energy lê a cada 5 s o identificador de boot, relógio monotônico, contexto, capacidade bruta, tensão em µV, corrente em µA, estado, USB, brilho e campos adicionais quando disponíveis. Arquivos /var/lib/ga36-energy/samples.jsonl e rotações .1 e .2, até 2 MiB cada. A análise usa cópias locais extraídas da partição Linux.

    python3 board/ga36/power/energy-report.py samples.jsonl*

O relatório estima mAh, mWh e corrente média do console agrupados por sistema e núcleo. Integra por trapézios apenas intervalos em descarga sem USB, mesmo boot e contexto, até 8 s. As diferenças de dois pontos ou mais entre amostras próximas são separadas para análise. Comparar com brilho igual. A atribuição representa o consumo total enquanto o emulador está ativo, incluindo painel e áudio.

O DTB presente na imagem confirma 3000 mAh, 119 mΩ e 3,3 a 4,2 V. A referência de projeto não comprova a capacidade útil da bateria. Não se alterou o kernel, a corrente de carga ou a curva de capacidade. O salto de 11% para 6% observado na Beta 1 permanece sem causa determinada. Conferir a tensão antes e após mudanças de carga, a corrente integrada e a eventual recuperação da porcentagem ao voltar ao menu. Sem descarga forçada.

## Testes e limpeza

Passaram os testes de teclas, áudio, indicadores, perfis de 60 Hz, brilho nos dez níveis, trocas de contexto, corrente integrada, interrupções e conexão USB. Verificados quatro envios no canal do RetroArch. Emulação ARM com amostras sintéticas e relógio simulado validou a rotação entre menu, PSX e menu. Teste ARM com GLES simulado cobriu 0 a 20%, limites e restauração de estado. A primeira tentativa de carregar o módulo em --help usou caminho com espaço e foi ignorada. A repetição com caminho sem espaço e resolução imediata dos símbolos carregou sem erro. Pendente validar no aparelho o desenho, a fluidez e os valores reais.

Verificações de arquivos, serviço, e2fsck -fn, fsck.vfat -n e SHA-256 completo no Ubuntu e no Windows. A limpeza por hash removeu a versão Windows substituída de 4 GiB. Temporários e cópias de partições removidos. Ubuntu manteve as bases esparsas das montagens, incluindo a nova base de 1,2 GiB. Espaço livre de 798 para 796 GiB no Ubuntu e de 31,56 para 31,57 GiB no Windows. Sem acesso ao cartão.
