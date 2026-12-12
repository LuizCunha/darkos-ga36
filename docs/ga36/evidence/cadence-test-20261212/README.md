# Resultado físico da imagem de cadência panel2

Quatro sessões do modo A com saída 0, relatório final e zero falhas de submissão. A expansão no primeiro boot passou de 3932160 a 117682176 setores em cerca de 44 segundos. O relatório de boot registrou zero unidades com falha.

| Núcleo | Taxa declarada | Tempo DRM combinado | Trocas concluídas/s | Intervalos de vários ciclos |
| --- | ---: | ---: | ---: | ---: |
| mGBA | 59,73 | 889,27 s | 44,13 | 9614/39241 (24,50%) |
| Snes9x 2005 | 59,92 | 253,07 s | 43,86 | 2812/11100 (25,33%) |

Os logs indicam modo único 640x480 a 55,687557 Hz nominais. A sequência DRM avançou 55,1307 ciclos/s nas quatro sessões. Usar soma de contagens menos um por sessão dividida pela soma das durações para trocas/s. Predominam intervalos de 18 e 36 ms. Uma lacuna indica mais de um ciclo entre conclusões e não equivale à porcentagem de quadros descartados pelo núcleo. Os dados agregados incluem menus e transições. Não medem diretamente a emissão de luz do painel.

O ALSA iniciou em modo síncrono. A falha do sequenciador MIDI é distinta da saída PCM. CPU do RetroArch entre 38,8% e 57,9% de um núcleo em média por sessão. Temperatura máxima amostrada de 57,7 °C. Esses valores não excluem picos de carga.

Próximo teste sugerido com áudio mantido e kernel inalterado. Contar entregas de vídeo do núcleo, chamadas EGL e tentativas DRM, incluindo esperas e omissões quando há troca pendente. Comparar com as conclusões na mesma janela para localizar a perda de cadência antes de alterar o painel.

Reproduzir com python3 analyze-cadence.py apontando para o diretório ga36-performance extraído. Logs brutos e diário ficam locais. Limpeza da cópia ext4 temporária após extração. Cartão lido sem escrita.
