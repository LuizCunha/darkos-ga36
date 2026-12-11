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
 sh tests/validate-root.sh /caminho/rootfs-armhf /pasta/nova-de-validacao /caminho/ga36-screen-test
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

Teste visual controlado (atualização de 10/12/2026):
ga36-screen-test desenha diretamente em fb0 sun4i-drmdrmfb, sem SDL, menu,
ROMs ou montagem de /roms. Valida resolução, formato, offsets e tamanho da
memória antes de escrever. Aceita somente 640x480 truecolor de 16/24/32 bits.
Não altera modo KMS, registros ou perfil elétrico do painel.
Usa VT8 em modo gráfico, sem getty concorrente; restaura memória/terminal ao
terminar ou receber SIGTERM/SIGINT/SIGHUP. O botão Power continua sob logind.

Ativação SOMENTE para imagem de diagnóstico: prepare-corrected-rootfs.py
--screen-test-binary [binário ARM validado] --visual-test. O helper verifica
o SHA256 contra a evidência. Sem --visual-test, a unidade é pulada.
Marca no rootfs: /etc/darkos-ga36/visual-test-enabled; não depende de EASYROMS.
O padrão aparece durante 90 segundos em cada boot dessa imagem: borda branca,
barras vermelha/verde/azul e quadriculado preto/branco. Depois segue a interface
ou recuperação. O teste funciona mesmo se a expansão dos jogos falhar.
Os serviços de interface/recuperação aguardam o término para não trocar de VT.

Compilar: arm-linux-gnueabihf-gcc -std=c11 -O2 -Wall -Wextra -Werror
-D_FILE_OFFSET_BITS=64 -D_TIME_BITS=64 ga36-screen-test.c -o ga36-screen-test
Validar sem dispositivo: qemu-arm-static -L [root ARM] ./ga36-screen-test
--self-test [preview.ppm]. As mesmas cores/pixels foram conferidas no nativo.
Prévia: docs/ga36/evidence/fsinfo-visual-20261210/expected-pattern.png.
Não confundir self-test em memória com confirmação visual no console.
