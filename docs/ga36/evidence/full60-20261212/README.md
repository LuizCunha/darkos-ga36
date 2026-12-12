# SNES a 60 Hz durante a partida

Imagem privada darkos-ga36-panel2-snes60-20261212.img de 4 GiB para panel2. A montagem em build-full60.py depende dos artefatos locais e da BIOS do backup pessoal. Não distribuir a imagem com a BIOS. O repositório contém apenas instruções, código e métricas. As partições foram verificadas e o prefixo de boot permaneceu idêntico ao da base.

## Teste no console

Após preservar partidas e gravar com Rufus, deixar DESEMPENHO.txt e 60HZ.TXT na raiz de EASYROMS. Não copiar marcadores antigos. Jogar SNES por 30 minutos, conferindo movimento, som e bateria. A solicitação de 60 Hz persiste durante a partida. Não há temporizador no modo contínuo. Se houver instabilidade, usar FN + Start ou Power curto, desligar e renomear 60HZ.TXT para OFF.TXT no PC. A inicialização e o menu mantêm o modo original.

Testar áudio do GBC pela pasta gbc. O perfil usa video_vsync desligado e audio_sync ativo. A pasta gb usa o perfil anterior. No PSX, iniciar uma corrida de fato. O arquivo bios/scph1001.bin já está incluído e foi relido byte a byte. O carregamento da BIOS é confirmado no laboratório. A compatibilidade da partida permanece pendente.

## Extensão opcional

Somente SNES solicita 60 Hz de fábrica nesta imagem. Manter DESEMPENHO.txt. Criar um marcador vazio por vez na raiz para testar outro sistema e remover para desfazer. Os nomes são 60HZ-GBA.TXT, 60HZ-GBC.TXT, 60HZ-GB.TXT, 60HZ-NES.TXT, 60HZ-MEGADRIVE.TXT, 60HZ-MASTERSYSTEM.TXT, 60HZ-GAMEGEAR.TXT e 60HZ-PSX.TXT. Não ativar antes de estabelecer a referência de áudio e BIOS. Priorizar conteúdo de 59,73 ou 60 FPS. Evitar forçar material PAL de 50 FPS. O modo solicitado não garante o número de quadros exibidos.

## Testes e limpeza

O teste de retenção preservou as últimas 20 de 27 sessões com relógio invertido e ignorou diretórios externos. As amostras de dois segundos cobrem até 40 minutos. A seleção de perfis foi validada para nove sistemas. Com QEMU ARM e saídas nulas, seis testes de até 120 quadros terminaram com código zero e relatório da biblioteca carregada. Taxas declaradas pelos núcleos de NES, Mega Drive e PSX de 60 FPS e GB, GBC e GBA de 59,73 FPS. A frequência física nestes sistemas ainda não foi aferida. Master System e Game Gear tiveram apenas a seleção testada.

O perfil GBC foi confirmado no RetroArch ARM. O PCSX-ReARMed carregou automaticamente a BIOS americana CRC32 37157331 para SCUS94194. Logs brutos mantidos localmente. Nenhum acesso ao cartão. Temporários e cópias da imagem anterior removidos após validação. Espaço livre final de 37,45 GiB no Windows.
