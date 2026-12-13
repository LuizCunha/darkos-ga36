# v0.9 Beta 1 • teste físico de 13/12/2026

O usuário observou resposta visual ao usar os botões de volume e brilho. A análise abaixo corrige a avaliação inicial da redução de brilho. Relatou som e imagem fluidos no PSX. O usuário não percebeu aviso de bateria.

## Energia

Aproximadamente 40% no início do dia de testes segundo o relato. O indicador passou de 11% para 6% em menos de um minuto ao trocar de sistema no EmulationStation. O diagnóstico ultimo-boot.txt mostra axp20x-battery em descarga, 15%, 3,520 V, −470 mA, USB offline, capacidade nominal declarada de 3000 mAh. O relógio do console indica abril, portanto não foi usado para calcular intervalos entre sessões.

Como referência aritmética, 5% de 3000 mAh são 150 mAh. Consumir isso em um minuto exigiria 9 A médios se a capacidade real fosse a nominal e a escala linear. A leitura de 470 mA foi feita em outro instante. Não permite calcular consumo no trecho, confirmar perda real de carga, diagnosticar desgaste ou atribuir a queda ao PSX.

O componente ControllerActivityComponent do código local prevê atualização a cada 10 s com indicador ativo. O monitor nos jogos verifica a carga após 8 s e depois a cada 20 s. Ele não salva a série temporal nem confirma a renderização dos alertas. Recomenda-se registrar tempo monotônico, capacidade, tensão, corrente, estado, USB e transições entre menu e jogo em uma sessão futura, sem suavizar ou atrasar alertas.

## Primeira tentativa de leitura

A leitura do diagnóstico FAT foi feita sem escrita. O Windows informou cancelamento da elevação antes do acesso à partição Linux. Não foi possível contar eventos de tecla, verificar erros de serviço ou extrair outros boots. Nenhuma cópia ext4 foi criada. Removidos os dois scripts temporários. Antes da análise havia 34,29 GiB livres no Windows e 798 GiB no Ubuntu. Sem nova imagem ou alterações no cartão.

## Leitura administrativa concluída

Confirmada a v0.9 Beta 1 panel2. Abertura física em FileAccess.Read, extração com debugfs da cópia no PC. Um boot registrado, SNES e PSX iniciados. Toque curto no Power em 602,58 s, desmontagem de /roms em 603,33 s e encerramento do diário em 604,21 s. Sem registro de desligamento por bateria nesta sessão.

### Controles

summary-b09.py processou journal.txt em tempo monotônico. keys.json contém 20 ações de volume com retorno 0 (13 aumentos e 7 reduções), 12 de brilho e nenhum volume-key-error. A confirmação visual é do usuário. O diário não indica a direção pedida nas ações de brilho. Registrou 50% quatro vezes, 60%, 70%, 80%, 90% e 100% quatro vezes.

O painel informou 5 de 10 níveis no boot. replay-b09.py executou os scripts instalados com arquivos temporários e máximo 10. A redução pedida de 50 para 45% arredonda para 5 de 10. Em todos os níveis de 1 a 10 o botão de reduzir manteve o nível, conforme brightness.json. O teste anterior com máximo 100 não cobriu o hardware. Corrigir por degraus inteiros com mínimo 1 e testar o percurso completo.

### Bateria

A única amostra do boot coincide com ultimo-boot.txt. Não há tensão ou corrente simultânea aos 11% e 6%. O kernel registrou fallback de corrente de carregamento na inicialização, sem evidência de relação com a queda em descarga. O nível de brilho chegou a 100%, sem dados para quantificar impacto.

O binário ES inclui o aviso e existe tradução. Não há confirmação de envio ou exibição no diário. alerts-b09.py usou os scripts instalados e o estado Discharging do diagnóstico. simulated-alerts.json é uma simulação de uma partida contínua com 15, 11, 6 e 5%, não uma série medida. A lógica gerou mensagens apenas em 15% e 5%. Uma nova partida reinicia o monitor. O menu tem controle de aviso independente. Recomenda-se registrar decisões e falhas de entrega, repetir o aviso em 10% e medir a bateria em intervalos curtos inclusive nas trocas de sistema.

Os scripts de reprodução usam root-after-performance.ext4 e extracted/ga36/boot-1.txt no diretório da análise local. A cópia de 2 GiB foi verificada e removida junto com os temporários. Diários brutos preservados localmente. Windows de 31,57 para 31,56 GiB livres, Ubuntu 798 GiB antes e depois. Cartão e firmware intactos.
