# v0.9 Beta 1 • teste físico de 13/12/2026

O usuário confirmou os ajustes de volume e brilho nos dois sentidos, com resposta visual a cada acionamento. Relatou som e imagem fluidos no PSX. Não houve confirmação de exibição dos avisos de bateria.

## Energia

Aproximadamente 40% no início do dia de testes segundo o relato. O indicador passou de 11% para 6% em menos de um minuto ao trocar de sistema no EmulationStation. O diagnóstico ultimo-boot.txt mostra axp20x-battery em descarga, 15%, 3,520 V, −470 mA, USB offline, capacidade nominal declarada de 3000 mAh. O relógio do console indica abril, portanto não foi usado para calcular intervalos entre sessões.

Como referência aritmética, 5% de 3000 mAh são 150 mAh. Consumir isso em um minuto exigiria 9 A médios se a capacidade real fosse a nominal e a escala linear. A leitura de 470 mA foi feita em outro instante. Não permite calcular consumo no trecho, confirmar perda real de carga, diagnosticar desgaste ou atribuir a queda ao PSX.

O componente ControllerActivityComponent do código local prevê atualização a cada 10 s com indicador ativo. O monitor nos jogos verifica a carga após 8 s e depois a cada 20 s. Ele não salva a série temporal nem confirma a renderização dos alertas. Recomenda-se registrar tempo monotônico, capacidade, tensão, corrente, estado, USB e transições entre menu e jogo em uma sessão futura, sem suavizar ou atrasar alertas.

## Alcance e limpeza

A leitura do diagnóstico FAT foi feita sem escrita. O Windows informou cancelamento da elevação antes do acesso à partição Linux. Não foi possível contar eventos de tecla, verificar erros de serviço ou extrair outros boots. Nenhuma cópia ext4 foi criada. Removidos os dois scripts temporários. Antes da análise havia 34,29 GiB livres no Windows e 798 GiB no Ubuntu. Sem nova imagem ou alterações no cartão.
