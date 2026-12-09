dArkOS-GA36 — perfis de controles — 09/12/2026

Base: power-prototype, incluindo áudio, brilho, bateria, expansão e diagnósticos.
Receita: darkos-ga36/board/ga36/controls.
Perfis preparados para o dispositivo com nome exato GA36-MB Gamepad.
EmulationStation tenta GUID e depois nome do dispositivo; o GUID de referência
não é a única forma de associar o perfil. Não aplicamos o perfil a outro controle.
RetroArch usa autoconfig/udev/GA36-MB.cfg, com driver udev.

Origem: goodluckOS commit 4598a3f911a5db88f2579b317db30e7d1064ebec,
kernel/drivers/ga36mb-gamepad.c e
rootfs/board/my-device/rootfs-overlay/etc/profile.d/sdl_controller.sh.
A ordem de códigos Linux dos botões declarados no driver foi conferida contra
linux/input-event-codes.h. Quatro eixos: ABS_X, ABS_Y, ABS_RX, ABS_RY.

Mapeamento provisório conforme a referência:
 B=0, A=1, X=2, Y=3; L=4, R=5, L2=6, R2=7;
 Select=8, Start=9, Fn=10, L3=11, R3=12;
 D-pad cima=13, baixo=14, esquerda=15, direita=16.
 Analógico esquerdo=eixos 0/1; direito=2/3, ambos os sentidos configurados.

Atalhos no RetroArch:
 Fn + Start: encerrar emulação e retornar à interface.
 Fn + X: abrir/fechar menu do RetroArch.
Não foi atribuído desligamento a uma combinação de botões.
Volume e brilho físicos ainda não possuem atalhos novos nesta etapa.

Validação realizada no ARM32 emulado:
- driver declara exatamente os 17 botões e quatro eixos esperados;
- XML EmulationStation tem os 17 índices sem duplicação;
- perfil RetroArch contém botões e oito direções analógicas;
- construção Docker concluída;
- imagens verificadas quanto a partições, hashes, gzip e região de boot.
Teste: test_mapping.py. Gerador reproduzível: generate.py.
Isso é validação de configuração; não foram injetados eventos físicos nem
executados jogos. Posição dos botões, orientação dos eixos, zona morta,
atalhos e associação automática ainda precisam de confirmação no GA36.

Comandos principais realmente executados:
 python3 board/ga36/controls/generate.py
 docker buildx build --platform linux/arm/v7 --load -t darkos-ga36:controls-prototype ...
 docker run ... python3 /tests/test_mapping.py (driver e cabeçalho somente leitura)
 bash work/build-controls-image.sh (exportação, montagem, validação e cópia)

Imagens: projeto_firmware/ga36-lab/images/controls-20261209.
Logs: projeto_firmware/ga36-lab/build/controls-20261209.
Nenhum cartão físico ou backup original foi alterado. Sem commit ou push.