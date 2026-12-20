# RC1 — homologação no GA36-MB V1.2 panel2 em 20/12/2026

Recomendação de avanço para v0.9 Stable de uso pessoal sem RC2, preservando o comportamento testado. O usuário confirmou que tudo funcionou bem. Escopo reduzido combinado após validações anteriores e comparação dos binários em [RC1](../rc091-20261220/README.md). Esta rodada contém uma inicialização com expansão e uma sessão de DraStic. Não inclui nova medição do segundo boot, outros emuladores, outros painéis ou teste de longa duração. Distribuição pública depende da revisão separada de BIOS, DraStic e licenças.

## Sistema

Versão RC1 confirmada. SHA256 da biblioteca ga36-drastic.so confere com o manifesto RC1. EASYROMS passou de 3932160 a 117682176 setores com verificação às 66,09 s. Windows indicou volume saudável com 60134637568 bytes. ES iniciado pelo systemd às 66,81 s, incluindo expansão. Esse instante indica início do serviço, não o primeiro quadro visível. Trocas entre 256x192 e 512x192, saída direta FN+Start, ES recriou janela e reconheceu controle e áudio. Desmontagem de /roms concluída às 618,13 s, poweroff.target às 618,68 s. Ext4 limpo, e2fsck -fn passou.

## Sessão de 331,137 s

AUTO, TOTAL, ESTÁVEL. Uma reaplicação no início seguida de 66 medições válidas a 59,975 Hz. Média de 59,49 apresentações/s nas janelas de jogo. 64 amostras a 1200000 kHz e máximo de 59,94 °C sem limitação observada. Sete recuperações na consulta e uma na escrita com reenvio. Oito eventos, 1,45/min frente a 2,21/min no Estável da Beta 6.6 em cenas diferentes. Sem falha final, escrita parcial ou problema percebido pelo usuário. O indicador de fila baixa passou de 0,35% para 0,81%. Acompanhar sem presumir que a redução de eventos seja definitiva.

Avisos já presentes na Beta 6.6 relativos ao registro térmico da GPU, conexão inicial do painel e restauração ALSA genérica. Lima iniciou e ga36-audio restaurou o alto-falante. No desligamento o systemd ignorou a ativação do console de recuperação por conflito com poweroff já solicitado. Sem bloqueio funcional observado. Usar ../nds966-20261220/report.py na pasta da coleta para reproduzir metrics.json.

## Preservação

Acesso físico somente leitura. Cópia Linux conferida por SHA256, analisada com debugfs, journalctl e e2fsck -fn. Removidos permanentemente cópia de 2 GiB e temporários de coleta. Logs locais e última imagem verificada preservados. C livre 133943463936 antes e 133862498304 bytes depois. Ubuntu 39 GiB livres antes e depois.
