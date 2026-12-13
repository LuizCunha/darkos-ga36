# Gran Turismo e áudio do PSX

O jogador relatou cortes breves mesmo após a melhora em 60 Hz. O registro anterior não permitiu confirmar a causa. A nova imagem é privada e contém a BIOS pessoal, sem jogos. Não publicar ou distribuir a imagem.

## Comparação no console

Preservar saves e states antes de gravar. Manter DESEMPENHO.txt e 60HZ-PSX.TXT. No primeiro teste deixar PSX-INFO.TXT como está. Jogar a mesma pista por pelo menos cinco minutos e verificar cortes na largada, nos motores e nas curvas, além de atraso do som. Sair com FN + Start e desligar normalmente.

| Arquivo na partição de jogos | Buffer solicitado | Sincronização de vídeo |
|---|---:|---|
| PSX-INFO.TXT ou nenhum dos seletores | 96 ms | ligada |
| PSX-SYNC.TXT | 96 ms | desligada |
| PSX-BASE.TXT | 64 ms da base atual | ligada |

Se necessário renomear PSX-INFO.TXT para PSX-SYNC.TXT no computador e repetir. PSX-BASE.TXT tem prioridade. A frequência de tela é independente do VSync. Permanecem os marcadores de 60 Hz para SNES, GBA, GBC e PSX da última rodada. Nenhum perfil dos outros sistemas foi alterado.

## Laboratório

Compilar psx-audio.c em ga36-psx-audio.so com arm-linux-gnueabihf-gcc -O2 -Wall -Werror -shared -fPIC e -ldl, no diretório indicado nos scripts. Usar verify-psx.py, test-pcm.py e build-psxaudio.py em diretório de saída sem imagem anterior.

O PCSX-ReARMed ARM carregou a BIOS e realizou 240 chamadas de escrita por perfil com ALSA null. O tamanho passou de 3072 para 4608 quadros. O teste com falhas simuladas preservou retornos e registrou uma escrita com EPIPE, duas recuperações e uma falha. Não somar write_epipe e recover_epipe, pois podem corresponder à mesma ocorrência. O arquivo pcm.json é salvo na saída normal e não contém áudio. Ausência de EPIPE não exclui cortes. Doze verificações do lançador passaram. Resultado auditivo pendente no hardware. O buffer adicional pode aumentar o atraso.

Imagem e partições verificadas. Cópias substituídas e temporários limpos. Logs locais preservados. Cartão não acessado.
