# Beta 1 – recuperação e inicialização no GA36-MB V1.2

A versão lida da partição Linux confirma a Beta 1 panel2. O script boot-compare.py recebe os diários da imagem de áudio PSX e da Beta 1 em formato journalctl -o short-monotonic, nessa ordem. O arquivo boot.json contém os tempos em segundos desde o início do kernel. Os marcadores de disponibilidade da tela, início do serviço e seleção do painel pelo lançador não medem a primeira imagem do menu nem incluem o bootloader.

| Versão e cenário | Serviço EASYROMS | Tela disponível | Serviço ES iniciado | Painel selecionado |
|---|---:|---:|---:|---:|
| Anterior, expansão | 63,75 | 72,53 | 72,61 | 76,97 |
| Beta 1, expansão | 63,29 | 71,84 | 71,92 | 76,28 |
| Anterior, normal | 18,84 | 27,90 | 27,97 | 32,36 |
| Beta 1, Reset durante o jogo | 26,41 | 35,34 | 35,42 | sem registro |
| Beta 1, Reset no EmulationStation | 26,05 | 35,14 | 35,22 | 39,62 |

A primeira inicialização chegou ao serviço ES 0,69 s antes, com uma única observação por versão. Não houve boot normal da Beta 1 sem reparo nesta rodada. A economia estimada de 8 s no caminho limpo continua pendente de medição.

O usuário confirmou que acionou o primeiro Reset durante uma partida e o segundo já no EmulationStation. Isso confirma visualmente o retorno ao menu após o primeiro Reset, embora falte o marcador do lançador no diário.

As duas reinicializações mostram recuperação do ext4 e do diário após interrupção, diferença 65:01/00 na FAT32, correção verificada, nova leitura limpa e montagem em /roms. Nenhuma ativação da tela de recuperação foi registrada. A verificação com reparo levou 23,838 e 23,701 s. O log do primeiro retorno acaba pouco depois do início do serviço ES. O segundo registra a seleção do painel, inicialização de áudio no ES e desligamento com desmontagem normal de /roms. A falha histórica de Reset em uma versão anterior interrompia a expansão antes da montagem. Não há tempo de sucesso para esse caso antigo.

Próxima medição com o cartão já expandido. Fazer duas partidas a frio com desligamento normal entre elas, sem Reset. Conferir EASYROMS ready clean e uma varredura por boot. Cartão lido sem escrita, relatórios brutos locais, cópia ext4 temporária de 2 GiB removida após validação.
