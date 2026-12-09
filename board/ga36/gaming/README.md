# Gaming ARM32 experimental — GA36

Base: imagem local darkos-ga36:rootfs-prototype (Debian trixie armhf).
Dockerfile usa compilação ARM emulada; não é teste de inicialização no console.

Componentes: EmulationStation-fcamod branch 351v, RetroArch Debian, Nestopia,
Gambatte, mGBA, Snes9x2005, PicoDrive e PCSX-ReARMed. Fontes e submódulos
são registrados em source-lock.txt e incorporados em /usr/share/darkos-ga36.
Nenhuma ROM ou BIOS acompanha o projeto.

Adaptação do frontend: retirada de dois includes sem uso (go2/audio.h e
drm/drm_fourcc.h) do Renderer_GLES10.cpp. Os usos correspondentes já estavam
comentados no upstream. O renderizador ativo usa SDL/OpenGL ES.

Overlay: português, configuração dos seis sistemas, launcher libretro,
serviço systemd no tty1 e permissão restrita para desligar/reiniciar pelo menu.
Contas continuam sem senha de login. O menu deve solicitar mapeamento dos controles.

Pendências de hardware: boot, perfil de painel, aceleração Lima, áudio e mixer,
brilho/bateria, analógicos, desempenho dos jogos e desligamento real.
A expansão automática de EASYROMS ainda não está implementada.

Reprodução: preparar os quatro diretórios de fontes nos commits de source-lock.txt,
com seus submódulos, copiar Dockerfile e overlay para o contexto e executar:

    docker buildx build --platform linux/arm/v7 --load -t darkos-ga36:gaming-prototype .

Preservar licenças e fontes correspondentes antes de redistribuir binários.
As imagens com região de boot extraída do backup pessoal não são artefatos públicos.
Correção adicional: SDL_GL_CONTEXT_MINOR_VERSION=0 e perfil SDL_GL_CONTEXT_PROFILE_ES explícito; o upstream definia MAJOR_VERSION duas vezes.
