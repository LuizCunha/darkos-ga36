# Beta 5 • DS e expansão • 17/12/2026

EASYROMS FAT32 saudável segundo o Windows. Partição expandida de 2.013.265.920 para 60.253.274.112 bytes até o fim do cartão. Volume útil de 60.134.637.568 bytes, livres 59.595.141.120. A leitura física foi interrompida pelo desaparecimento temporário do dispositivo. Retomada após verificar identidade, geometria e comparar os primeiros e últimos 4 MiB do trecho copiado. e2fsck -fn na cópia sem erros. Nenhuma escrita no cartão.

Executar python3 compare.py CAMINHO_DA_PASTA_ga36-performance para cada rodada em separado. O arquivo summary.json da rodada anterior foi salvo como beta4.json. Triplas indicam mínimo, média e máximo. A seção steady utiliza as janelas 31 a 76, cerca de 92 s após o primeiro minuto. Cenas não sincronizadas.

| Versão e threads | Ciclos/s | Buffers novos/s | Descarte |
|---|---:|---:|---:|
| Beta 4, 1 | 10,37 | 10,00 | 3,59% |
| Beta 4, 2 | 37,61 | 36,04 | 4,16% |
| Beta 4, 3 | 20,84 | 19,56 | 6,13% |
| Beta 4, 4 | 13,31 | 12,68 | 4,67% |
| Beta 5 A, 3 | 17,78 | 4,43 | 75,05% |
| Beta 5 B, 3 | 18,97 | 6,32 | 66,69% |

JIT 24. Nas sessões completas A e B atingiram 25,07 e 21,24 ciclos/s, influenciadas pelo início. Recuperações ALSA por mil escritas em A, B e Beta 4 com três threads foram 140,56, 168,33 e 162,12. Não equivalem a cortes audíveis. Sem ganho sustentado observado com descarte agressivo. Recomenda-se desativá-lo e medir o custo de CPU e renderização antes de definir novo padrão.

Limpeza permanente da cópia verificada e scripts temporários. Logs locais preservados. C antes/depois em bytes 114303676416 / 114455969792. Ubuntu 39 GiB livres antes e depois.
