# Prévia de 60 segundos e testes de sistemas

O ES registrou sete sessões. A retenção das últimas cinco removeu os dois registros de SNES do diretório ativo. A busca pelas estruturas JSON de vídeo na cópia local recuperou um relatório final com retorno de modo e outro com o modo original, compatíveis com as durações e a ordem do diário. Sem nomes de jogos nos relatórios publicados.

| Trecho | Tempo medido | Hz pela sequência DRM | Trocas/s | Intervalos de vários ciclos |
|---|---:|---:|---:|---:|
| Prévia | 58,408 s | 59,975 | 56,397 | 198/3294 (6,01%) |
| Restante incluindo transição | 107,478 s | 54,783 | 52,141 | 273/5604 (4,87%) |
| Segunda sessão, original | 103,499 s | 55,131 | 52,773 | 236/5462 (4,32%) |

A prévia começa antes do primeiro evento de vídeo. O primeiro intervalo após a restauração está no segundo trecho. A sequência estabilizada nos últimos 83,73 s mediu 55,13 Hz. O ganho de 8,16% em trocas/s frente ao restante não assegura maior regularidade. A proporção de lacunas não equivale à de quadros descartados pelo emulador. Nenhuma falha de submissão DRM. Executar compare-preview.py com trial-8899.json para reproduzir o corte.

Analógico confirmado pelo proprietário em GBA e SNES. Bateria indicou 69% e pouca queda, sem aferição externa. GB e Mega Drive testados sem problema relatado. GBC usa Gambatte a 59,73 FPS e herda VSync ligado. Hipótese de áudio entrecortado por sincronização com o modo original. Testar VSync desligado e áudio sincronizado apenas no perfil GBC. Não há medição de trocas para esse núcleo.

PSX carregou o PBP e usou BIOS HLE por ausência de BIOS no cartão. O núcleo PCSX-ReARMed com recompilador dinâmico registrou reserved instruction e NI em 80029ff8. O processo terminou com código zero e salvou SRAM. O SHA-256 do PBP coincide com a cópia extraída do backup. Testar primeiro a BIOS do backup e confirmar o carregamento. Se persistir, comparar com interpretador quando disponível. Causa ainda não isolada.

Nenhuma escrita no cartão. Cópia ext4 temporária de 2 GiB removida após verificação. Logs brutos mantidos localmente.

## Avaliação do jogador

O jogador percebeu a imagem mais fluida durante a prévia de 60 Hz no SNES e relatou áudio perfeito antes e depois do retorno à frequência original. A preferência pela prévia acompanha o aumento das trocas por segundo, apesar da maior proporção de intervalos irregulares. Recomenda-se validar o modo em uma partida prolongada antes de adotá-lo por padrão.
