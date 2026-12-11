GA36 — seleção explícita do painel e visibilidade do primeiro boot

Camada final, aplicada DEPOIS de boot-review. Não substitui o driver/DTB.
O primeiro boot registrou lima em card0 e sun4i-drm/DSI em card1, conectado
com modo 640x480, framebuffer fb0 e brilho 1/10. A SDL 2.32.4 já possui
autodetecção de DRM: card1, isoladamente, não comprova causa de tela preta.
EmulationStation não chegou a iniciar por falha da expansão EASYROMS.

Esta camada:
- Substitui o teste fixo de existência de card0 pelo painel DSI conectado,
  modo 640x480 e dispositivo acessível ao usuário que inicia a interface.
- Aguarda até 15 segundos pela disponibilidade; recusa ambiguidades.
- Define SDL_KMSDRM_DEVICE_INDEX a partir desse painel e mantém a exigência
  de DRM master. Não força a GPU de renderização Lima a ser a saída KMS.
- A recuperação usa a mesma seleção; RECOVERY.txt e falha de montagem de
  /roms continuam tendo prioridade. A autenticação existente é preservada.
- Aplica mínimo de 50% de brilho somente no primeiro boot sem preferência
  salva. Brilho alto existente e preferências salvas (inclusive baixo/zero)
  são preservados. A unidade executa depois de systemd-backlight e não
  bloqueia a interface se não puder inicializar o brilho.
- Registra escolha/erro no journal e acrescenta diagnóstico de brilho real,
  energia do backlight, framebuffer e terminal ativo aos relatórios.

O drop-in de EmulationStation limpa ConditionPathExists herdadas para retirar
card0, mas reaplica !/roms/RECOVERY.txt. Os demais drop-ins de recuperação,
saída normal e proteção de desligamento permanecem ativos.
O backend KMS de RetroArch 1.20.0 percorre dispositivos buscando recursos,
conector e encoder: não recebe o índice da SDL nem exige alteração para card1.

Testes sem hardware:
 python3 tests/test-display.py
 sh tests/validate-root.sh /caminho/rootfs-armhf /pasta/nova-de-validacao
Requer Ubuntu com Python3, QEMU ARM estático, systemctl e uma raiz Debian
ARM32 com Python 3.13/systemd 257. Usa só arquivos e uma cópia da raiz;
não monta volumes, não inicia serviços e não acessa o cartão físico.
São 16 testes: numeração variável, GPU sem saída, HDMI, atrasos, permissões,
modo ausente, ambiguidade, timeout, execução/erro, recuperação e brilho salvo.

Para a PRÓXIMA imagem, reconstruir as camadas desde integration (expansão
corrigida) até boot-review, depois:
 docker buildx build --platform linux/arm/v7 --load -t darkos-ga36:display-prototype .
Usar o export dessa última camada com o assemble.py atualizado, que remove
marcadores de contêiner. Dockerfile recusa base sem ga36-fatresize corrigido.
Nesta etapa não foi gerada nova imagem nem executado build Docker completo.

Limites: nenhum pixel, DRM master, EGL/GBM, temporização do painel ou brilho
físico foi validado no emulador. Os perfis panel1/panel2 não foram trocados
nem considerados confirmados. É necessário novo boot no console.

Fontes consultadas:
https://wiki.libsdl.org/SDL2/SDL_HINT_KMSDRM_DEVICE_INDEX
https://raw.githubusercontent.com/libsdl-org/SDL/release-2.32.4/src/video/kmsdrm/SDL_kmsdrmvideo.c
https://raw.githubusercontent.com/libretro/RetroArch/v1.20.0/gfx/drivers_context/drm_ctx.c
https://raw.githubusercontent.com/systemd/systemd/v257/src/backlight/backlight.c
