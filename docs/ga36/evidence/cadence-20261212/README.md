# Panel2 e cadência de vídeo

Os modos A e C tiveram áudio perfeito e nenhuma diferença perceptível segundo o teste anterior. A imagem usa A por padrão, com sincronização de áudio, VSync desligado e vídeo sem thread separada. Apenas DESEMPENHO.txt é necessário.

O driver panel2 usa 30 MHz e totais de 1040 por 518, cerca de 55,69 Hz nominais. Para 60 Hz com esses totais seriam necessários 32,3232 MHz. O suporte a essa frequência está em aberto. Mantivemos a inicialização e o kernel.

O arquivo flips.json separa submissões aceitas de eventos de conclusão DRM. Comparar a sequência e o tempo dos eventos para estimar a frequência e procurar intervalos longos. Os eventos não medem diretamente a imagem física. Sem eventos válidos, a frequência permanece desconhecida. Os registros parciais a cada cinco segundos reduzem perdas em saídas abruptas.

## Validação em laboratório

Os scripts usam caminhos locais do Ubuntu. Compilar flip-probe.c com arm-linux-gnueabihf-gcc -O2 -shared -fPIC -Wall -Werror, incluindo headers/usr/include e headers/usr/include/libdrm de libdrm-dev, com -ldl -pthread. Usar ga36-flip.so no diretório de trabalho do teste check-cadence.sh.

Eventos ARM simulados cobriram três conclusões, um pedido ocupado e uma lacuna. O RetroArch ARM com drivers nulos confirmou o perfil A. O laboratório FAT32 testou sete casos e uma cópia virtual expandida de 60.253.274.112 bytes com fsck.fat ARM. A recuperação automática se limita ao volume já expandido e aos diagnósticos reconhecidos. Outros danos podem impedir a montagem.

## Teste físico pendente

Salvar jogos e partidas antes de regravar. Manter DESEMPENHO.txt e jogar dois minutos de SNES e dois de GBA, com rolagem contínua. Sair de cada jogo com FN + Start. Desligar normalmente pelo menu e reconectar para leitura. Evitar Reset. Registrar falhas de áudio e saltos de imagem por jogo.
