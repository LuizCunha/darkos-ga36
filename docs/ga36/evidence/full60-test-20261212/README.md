# Rodada de 60 Hz contínuos no SNES

O diário, o EmulationStation e o coletor confirmam cinco sessões. Todas terminaram com código 0, relatórios finais e zero falhas de submissão DRM. Não houve sessão de NES ou Nestopia. A pasta nes do cartão estava vazia. GB e GBA também foram registrados.

| Sistema | Janela DRM em segundos | Hz da sequência | Trocas/s | Intervalos com lacuna | CPU média em equivalentes de um núcleo | Pico térmico em °C |
|---|---:|---:|---:|---:|---:|---:|
| GB | 154,34 | 55,13 | 55,13 | 0% | 20,8% | 44,1 |
| GBA | 67,78 | 55,13 | 44,17 | 24,25% | 59,8% | 48,9 |
| GBC | 111,81 | 55,13 | 46,12 | 19,47% | 25,0% | 48,0 |
| PSX | 222,85 | 55,13 | 55,01 | 0,07% | 52,3% | 54,8 |
| SNES | 1795,49 | 59,97 | 57,90 | 3,41% | 40,5% | 60,8 |

Executar performance-full60.py com o diretório ga36-performance extraído. As médias incluem transições e menus. O intervalo DRM cobre da primeira à última confirmação e pode divergir do tempo de conteúdo. As lacunas correspondem a intervalos que atravessaram mais de um ciclo. Trocas concluídas não medem os quadros distintos do jogo.

## Resultados

O RetroArch informou 30 minutos no SNES. Modo contínuo aceito sem retorno registrado. O núcleo entregou 60,09 quadros/s. Nenhuma falha EGL. A prévia anterior teve 56,40 trocas/s e 6,01% de lacunas. A mudança de duração e de cenas impede atribuir a diferença exclusivamente à configuração. Jogador satisfeito com o SNES.

O GBC usou o perfil com VSync desligado e áudio sincronizado. O jogador notou melhora. Permanecem lacunas visuais. Testar 60HZ-GBC.TXT separadamente, se desejado.

O PCSX-ReARMed carregou scph1001.bin, CRC32 37157331, e salvou SRAM. O jogador confirmou uma corrida, com som picotado. O núcleo declarou 60,00 FPS e 44100 Hz de áudio. O perfil base tem VSync ligado e a sessão usou o painel original. A diferença para 55,13 Hz é uma hipótese. Não há registro explícito de esvaziamento de buffer nem saturação sustentada nas amostras de dois segundos. Houve apenas um intervalo de CPU acima de 90% de um núcleo em 112. Isso não exclui picos breves. A falha MIDI é distinta da saída ALSA PCM inicializada. Não há gravação de áudio.

Próximo teste no mesmo trecho do PSX com 60HZ-PSX.TXT e DESEMPENHO.txt. Esse perfil também ativa espera limitada na apresentação. Se o problema continuar, avaliar um perfil de áudio dedicado antes de alterar outras opções.

Cartão apenas lido. Cópia local ext4 de 2 GiB removida após verificação. Logs brutos locais, imagem atual e backup preservados. Espaço livre final no C em torno de 36,97 GiB.
