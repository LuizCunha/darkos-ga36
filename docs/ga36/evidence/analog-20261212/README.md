# Analógico esquerdo e prévia de 60 segundos

A imagem final é darkos-ga36-panel2-analogico-60s-20261212.img, manifesto final-60s.json. A montagem anterior de 30 segundos foi substituída. Usar compile-60s.py, check-60s.sh e build-60s.py no laboratório. O teste simulado confirmou a prévia ativa após 31 segundos e o retorno no primeiro pedido de troca aos 60 segundos. O supervisor verifica o retorno em torno de 76 segundos. Manter PREVIA60.TXT e DESEMPENHO.txt para o primeiro jogo SNES.

Os dados físicos em flips.json e stats.json são da rodada anterior com prévia de 30 segundos. A sequência avançou 1717 ciclos em 28,628687 s, com 1620 intervalos entre conclusões, ou 59,975 Hz e 56,59 trocas/s. O modo original foi restaurado. Ambas as sessões terminaram normalmente.

A configuração ES continha os eixos 0 a 3 e o RetroArch reconheceu o controle na porta 1. O teste do RetroArch ARM mostrou modo de conversão 0 na base e 3 nos perfis novos. O analógico esquerdo passa a simular o direcional. O direito segue sem função digital adicional. Validar em GBA e SNES quatro direções, diagonais, repouso, direcional físico, FN + Start e contagem de jogos em português. A prévia depende do progresso da apresentação. Se houver tela preta persistente, usar FN + Start ou toque curto em Power. O marcador é consumido antes do jogo.

Cartão apenas lido. Cópia ext4 temporária e imagens substituídas removidas após verificação. Logs brutos mantidos localmente.
