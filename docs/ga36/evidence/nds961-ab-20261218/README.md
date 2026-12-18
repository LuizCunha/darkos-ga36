# Beta 6.1 • sessões de 18/12/2026

Executar analyze.py a partir dos registros locais com extracted/ga36-drastic e extracted/ga36-performance. Recorte específico destas sessões. Usar a sequência de inicializações porque o relógio do aparelho diverge do calendário civil.

O journal mostra dois períodos de desempenho na primeira inicialização e dois na segunda. Os três primeiros correspondem ao DeSmuME, todos com retorno 0. No quarto o kernel identificou o DraStic. O log mostra GA36 pad ready, GA36 DraStic FN+Start direct e gravação da configuração. O ES registrou lançamento às 16h44min37s, recriação da janela às 16h48min38s, controle e áudio restaurados. Saída direta confirmada.

Há uma única sessão do DraStic. O usuário informou que criou o marcador e depois o removeu para testar novamente. Estava ausente na coleta. O lançador só consulta o marcador no início do DraStic e não registra o valor. Não é possível isolar o efeito do filtro. Os modos de tela mudaram entre as orientações 0, 1, 2 e 3. Mensagens de orientação acumuladas no fim do log impedem o alinhamento seguro com as apresentações. A configuração por jogo salvou orientação 0, escala 2, inversão ativa e descarte zero.

100 janelas somam 238,742 s. Mediana das taxas 54,64 apresentações SDL/s, taxa global 30,09. Fases descritivas por mudança de taxa, sem atribuir ao filtro ou ao layout: janelas 1–53 a 54,80, 54–90 a 2,74, 91–100 a 51,06. Duas gravações de configuração. O contador não mede ciclos do jogo.

Para DeSmuME, modes em summary.json traz uma tela e duas telas nessa ordem. Descartadas janelas com transição. Médias em ciclos/s nas sessões 1, 2 e 3 respectivamente de 36,35/33,69, 33,00/34,35 e 19,93/21,91. Amostras e cenas distintas não sustentam vantagem de um modo. A terceira sessão só teve três janelas válidas de uma tela.

Leitura física sem escrita. e2fsck -fn na cópia sem erros. Registros extraídos preservados. Exclusão direta do arquivo verificado de 2 GiB e scripts temporários, sem Lixeira. C livre de 109,31 a 109,29 GB e Ubuntu 39 GiB antes e depois.

## Relato visual e próximo teste

O menu do DraStic fica limpo e as listras reaparecem ao voltar ao jogo. Verificar a renderização do conteúdo, a escala e a textura do jogo. Não há captura que permita identificar a causa. A queda de apresentações é compatível com navegação no menu, sem duração confirmada. No ES os dois nomes aparecem cortados como Nintendo, o que impede escolher com segurança. Priorizar rótulos curtos DraStic e DeSmuME, confirmar se o tema exibe o mesmo logotipo e registrar o estado do filtro e mudanças de layout no mesmo fluxo com tempo monotônico. Repetir o mesmo trecho em duas sessões do DraStic.
