# Gran Turismo no PSX – comparação dos perfis A e B

Duas sessões de SCUS94194 com BIOS de CRC32 37157331, painel a 59,9748 Hz, sincronização de áudio ativa e buffer ALSA de 4608 quadros (96 ms solicitados). Perfis confirmados pelos argumentos e pelos logs de configuração. As duas partidas salvaram SRAM e encerraram com código zero. Sem falhas de submissão de vídeo ou de recuperação ALSA.

| Indicador | A – psx-buffer | B – psx-sync |
|---|---:|---:|
| VSync | ligado | desligado |
| Tempo de conteúdo | 8 min 46 s | 4 min 25 s |
| Chamadas de escrita | 31596 | 15963 |
| Recuperações EPIPE | 4 | 2 |
| Recuperações por minuto | 0,456 | 0,453 |
| Recuperações por 10 mil escritas | 1,266 | 1,253 |
| Trocas concluídas por segundo | 59,912 | 53,935 |
| Intervalos de vários ciclos | 12/31593 (0,04%) | 1580/14324 (11,03%) |
| CPU média relativa a um núcleo | 49,2% | 51,9% |
| Temperatura máxima amostrada | 54,6 °C | 54,9 °C |

Preferir A. Não há vantagem de áudio demonstrada em B e a apresentação ficou menos regular. Em B, 1566 intervalos de 33 ms contra 6 em A. A frequência do painel não é o número de imagens distintas do jogo.

Contar somente recover_epipe, sem somar retornos de escrita. As taxas usam a duração de conteúdo do RetroArch e incluem possíveis eventos de inicialização ou saída. Os contadores não gravam áudio, duração do corte ou instante da recuperação. Não é possível atribuir cada evento a um corte percebido nem localizar os eventos na corrida. Duas sessões de duração desigual e seis recuperações não estabelecem equivalência. A métrica não tem referência comparável no perfil antigo de 64 ms.

Para voltar a A, renomear PSX-SYNC.TXT para PSX-INFO.TXT mantendo 60HZ-PSX.TXT e DESEMPENHO.txt. Próximo teste sugerido se ainda houver cortes em A: repetir mesma pista e duração com registros temporais das recuperações antes de aumentar a latência.

Reproduzir com psx-ab.py apontando para a pasta ga36-performance extraída. Cartão somente lido. Removida a cópia ext4 de 2 GiB após verificação. Logs locais e imagem preservados.

## Avaliação do jogador em 13/12/2026

O jogador preferiu A. Não percebeu cortes de áudio durante os testes. Em A, o som de fundo pareceu mais baixo do que em B, mas o áudio foi mais fluido. Não percebeu diferença na fluidez da imagem. Os eventos de recuperação ALSA não indicam, por si só, um corte audível. Não houve medição objetiva do volume.

Manter A como referência para Gran Turismo, com 96 ms, VSync ligado e 60 Hz. Não há indicação de aumentar a latência ou mudar o volume global com base neste teste.
