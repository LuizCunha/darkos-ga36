Revisao integrada do boot GA36 — 09/12/2026

Correcao: OnSuccess do EmulationStation tambem solicita o console de recuperacao.
Antes, apenas OnFailure fazia isso: uma saida normal podia deixar a tela sem
interface e sem trocar para tty2. O novo ExecCondition so permite a troca nos
estados starting, running ou degraded. Durante stopping/desligamento, bloqueia.
A autenticacao do console continua exigindo senha; nenhum novo acesso foi criado.

Revisao das dependencias:
- Expansao e verificacao FAT precedem roms.mount; falha bloqueia essa montagem.
- Frontend depende de /roms; seletor de recuperacao aguarda a tentativa de montagem,
  mas nao exige seu sucesso. Console tty2 nao depende de EASYROMS.
- Audio precede frontend por ordenacao, sem Requires; falha de audio nao cancela
  o frontend por dependencia. AudioManager registra falhas SDL sem abortar.
- Indicador de bateria trata capacidade invalida como indisponivel.
- Diagnosticos nao sao requisito da interface.
- Audio tem ExecStop para salvar estado; sua ordem Before=frontend implica
  parada da interface antes da gravacao do estado de audio.
- EASYROMS usa pass=0 no montador: fsck e executado pelo servico de expansao,
  evitando concorrencia entre verificacao de filesystem e redimensionamento.

Testes ARM32 emulado:
- 3 testes Python, incluindo 8 estados para o bloqueio do console.
- Verificacao estatica integrada do grafo systemd, incluindo multi-user.target,
  montagem, expansao, frontend, audio, diagnosticos, seletor e getty tty2.
- ConditionPathExists testada sem RECOVERY.txt, com arquivo e apos remocao:
  interface permitida, bloqueada, permitida respectivamente.
Esses testes nao executam boot real, falhas reais de cartao nem desligamento.
Dependencias verificadas nao garantem disponibilidade de tela/USB no GA36.

Build: Dockerfile sobre recovery-prototype; preserva senha ja configurada.
Teste: python3 test_boot.py no container; sh < check.sh em container descartavel.
A imagem local e privada; nao publicar senha, hashes de senha, backups ou imagens.

Primeiro teste no aparelho quando houver cartao separado:
1. Conferir SHA256SUMS da imagem escolhida e manter o cartao original intacto.
2. Gravar somente apos identificar e autorizar o dispositivo correto.
3. Testar primeiro o console com teclado USB/OTG e RECOVERY.txt em EASYROMS.
4. Se houver tela e login, consultar ga36-recovery-status e coletar diagnosticos.
5. Remover RECOVERY.txt, reiniciar e conferir interface, controles e audio.
6. Testar brilho, bateria e desligamento seguro; salvar logs antes de trocar painel.
Se nao houver tela, nao concluir que o boot funcionou: avaliar a outra variante
com procedimento controlado e, se necessario, diagnostico serial apropriado.
Atualização de 10/12/2026: aplicar board/ga36/display como camada final.
Ela substitui a checagem fixa de card0 por seleção do painel DSI e prepara
o brilho do primeiro boot. Ver display/README.txt e o relatório
docs/ga36/CORRECAO-DISPLAY-20261210.txt antes de gerar a próxima imagem.
