# v0.9 Beta 2 • teste físico analisado em 14/12/2026

Um boot, 476 amostras em descarga sem USB, de 10,353 a 2385,353 s após o início do kernel. Maior intervalo 5,002 s. Sete quedas de um ponto, de 99% a 92%. Tensão entre 3,9875 e 4,1162 V. A sessão não reproduziu a faixa de 11% a 6% investigada anteriormente. A leitura de corrente integrada por trapézios nos 475 intervalos estima 277,29 mAh e média de 420,31 mA. Isso equivale a 9,24% dos 3000 mAh nominais. A diferença frente aos sete pontos indicados não determina capacidade útil ou calibração.

| Contexto | Tempo integrado | Média (mA) | Carga (mAh) |
|---|---:|---:|---:|
| Sistema | 60 s | 393,54 | 6,56 |
| Menu | 45 s | 383,67 | 4,80 |
| SNES | 2095 s | 420,90 | 244,94 |
| NES | 150 s | 437,28 | 18,22 |

O total inclui 25 s de transições excluídas dos grupos. Corrente do aparelho inteiro. NES ficou 3,9% acima do SNES nesta amostra curta. Nenhuma partida de GBA ou PSX registrada. Brilho fixo em 5/10. Zero eventos de brilho. Volume com 20 aumentos e 8 reduções, todos com retorno 0. Zero alertas no menu ou no RetroArch, esperado com mínimo de 92%. Não foi possível avaliar a exibição ou a redução de brilho. Power curto e desmontagem de /roms confirmados.

## Áudio do NES

O usuário relatou cortes. O lançador instalado usa Nestopia com VSync global ativo, sem perfil específico ou marcador 60HZ-NES.TXT. O SNES tinha 60HZ.TXT e perfil de sincronização por áudio. O modo original calculado pelo driver é 30000000 / (1040 × 518) ≈ 55,69 Hz. Verificação byte a byte do núcleo e do RetroArch contra a base local, seguida de teste ARM sem áudio físico com ROM sintética NTSC, retornou 60,00 FPS e 48000 Hz. A região do jogo testado no aparelho não foi medida.

A falha de restauração ALSA do udev precedeu o sucesso do serviço de áudio do GA36. A ausência de /dev/snd/seq apareceu nos dois emuladores. Sem subfluxos de áudio registrados ou medições detalhadas de quadros. A hipótese principal é a sincronização. Comparar a mesma cena com apenas o marcador do NES a 60 Hz e depois, se necessário, testar sincronização por áudio mantendo o painel a 60 Hz. Registrar tempos de quadro e áudio antes de decidir.

## Evidências e limpeza

analyze92.py recebe o caminho de board/ga36/power/energy-report.py no diretório local com journal.txt e extracted/ga36-energy. Em results.json, first, last e steps usam segundos, porcentagem, µV, µA, brilho bruto, contexto e USB. nes-probe92.sh registra o ensaio no ambiente local, que depende de nova cópia da partição para conferir os binários. Acesso físico somente leitura. Diários originais mantidos localmente. Cópia ext4 de 2 GiB removida após conferência do hash, temporários e ROM sintética removidos. Windows de 31,57 para 31,55 GiB livres, Ubuntu 796 GiB antes e depois. Sem alteração de firmware ou cartão.
