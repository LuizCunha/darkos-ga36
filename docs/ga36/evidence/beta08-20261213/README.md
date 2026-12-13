# dArkOS-GA36 v0.8 Beta 1 – GA36-MB V1.2, panel2

Imagem privada de teste com BIOS pessoal. Não redistribuir. Nenhum acesso ao cartão físico nesta etapa. A imagem ainda precisa de validação no console.

## Reset e inicialização

O registro antigo do Reset contém a diferença 65:01/00 e nenhuma outra lesão estrutural. A correção anterior já reconhecia esse caso. Esta versão reproduz o diagnóstico histórico, cobre também o contador FSInfo desconhecido confirmado em disco e mantém a recusa de reparos genéricos. A correção verifica as cópias da FAT, preserva os metadados originais e executa nova leitura após a escrita. Nove casos do laboratório passaram, incluindo rejeições sem alteração e preservação de uma partida sintética.

Na segunda inicialização do diário da rodada PSX A/B, o serviço de expansão começou em 8,536 s. A primeira verificação terminou em 18,947 s e a segunda em 27,308 s. A saída de vídeo estava pronta em 27,896 s. O intervalo de 8,361 s entre verificações dá uma estimativa do ganho possível nesse cartão. Não foi cronometrado o novo boot físico. A primeira inicialização ainda exige expansão e verificação completa.

Em layout já expandido e coerente, o novo caminho mantém uma verificação somente leitura e dispensa partx, sincronização global e segunda varredura redundante. Um reparo continua exigindo nova verificação. A rotina de crescimento permanece para expansão inicial ou incompleta. No arquivo virtual de 60.253.274.112 bytes, o fsck ARM executou uma vez no boot limpo e duas após cada um de três cenários de Reset. A margem entre o volume FAT e a partição é de 1 MiB.

## Uso diário

SNES, GBA, GBC e PSX mantêm os marcadores de 60 Hz. PSX usa o perfil A de 96 ms com VSync. Sem DESEMPENHO.txt, a execução dispensa a coleta de partidas, logs detalhados e amostragem por processo. Os diagnósticos de boot permanecem. Criar DESEMPENHO.txt para voltar a coletar dados de jogo. Não copiar marcadores antigos ao restaurar saves.

## Validação

Ensaios locais com run-beta.py, test-beta64.py, compile-beta.py, test-daily.py, test-daily.sh e build-beta08.py usando as bases privadas do laboratório em diretório de saída livre. O teste diário verificou 18 seleções e o caminho ARM simulado. A montagem verificou os arquivos instalados, prefixo de boot, partições e BIOS. Limpeza dos intermediários e da versão substituída após conferir a imagem final no Windows.

No console, preservar partidas antes da gravação. Não interromper a expansão. Incluir um jogo no diretório correto para o ES ter um sistema visível. Cronometrar dois boots normais após a expansão. Para validar Reset, preferir um cartão de teste sem saves importantes e o menu ocioso, fora de qualquer gravação. Se surgir login, desligar normalmente e preservar os logs. Não presumir que Reset é um desligamento seguro.
