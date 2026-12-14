ARG BASE_IMAGE=darkos-ga36:rootfs-prototype
FROM ${BASE_IMAGE} AS runtime
ARG DEBIAN_FRONTEND=noninteractive
RUN printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d && chmod 755 /usr/sbin/policy-rc.d && \
    apt-get update && apt-get install -y --no-install-recommends \
    retroarch retroarch-assets libretro-core-info libretro-nestopia libretro-gambatte libretro-mgba \
    libsdl2-2.0-0 libsdl2-mixer-2.0-0 libfreeimage3 libfreetype6 libcurl4t64 \
    libvlc5 vlc-plugin-base libgles1 libegl1 fonts-dejavu-core && \
    rm /usr/sbin/policy-rc.d && rm -rf /var/lib/apt/lists/*
FROM runtime AS builder
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake pkg-config git gettext python3 zlib1g-dev \
    libsdl2-dev libsdl2-mixer-dev libfreeimage-dev libfreetype6-dev \
    libcurl4-openssl-dev libasound2-dev libgles-dev libegl-dev libvlc-dev rapidjson-dev && \
    rm -rf /var/lib/apt/lists/*
COPY es /src/es
RUN sed -i '\|^#include <go2/audio.h>|d;\|^#include <drm/drm_fourcc.h>|d' /src/es/es-core/src/renderers/Renderer_GLES10.cpp && \
    cmake -S /src/es -B /src/es-build -DGLES=ON -DCMAKE_BUILD_TYPE=Release && \
    cmake --build /src/es-build -j4 && \
    mkdir -p /artifacts/es && cp /src/es/emulationstation /artifacts/es/ && \
    cp -a /src/es/resources /artifacts/es/ && \
    cp /src/es/LICENSE.md /artifacts/es/LICENSE.md
COPY snes9x2005 /src/snes9x2005
RUN make -C /src/snes9x2005 -j4 platform=armv7-neon-hardfloat && \
    mkdir -p /artifacts/cores && cp /src/snes9x2005/*_libretro.so /artifacts/cores/
COPY picodrive /src/picodrive
RUN make -C /src/picodrive -f Makefile.libretro -j4 platform=armv7-neon-hardfloat && \
    cp /src/picodrive/*_libretro.so /artifacts/cores/
COPY pcsx_rearmed /src/pcsx_rearmed
RUN make -C /src/pcsx_rearmed -f Makefile.libretro -j4 platform=armv7-neon-hardfloat && \
    cp /src/pcsx_rearmed/*_libretro.so /artifacts/cores/
RUN sed -i 's/SDL_GL_CONTEXT_MAJOR_VERSION, 0/SDL_GL_CONTEXT_MINOR_VERSION, 0/; /SDL_GL_SetAttribute(SDL_GL_CONTEXT_MAJOR_VERSION, 1);/a\        SDL_GL_SetAttribute(SDL_GL_CONTEXT_PROFILE_MASK, SDL_GL_CONTEXT_PROFILE_ES);' /src/es/es-core/src/renderers/Renderer_GLES10.cpp && \
    cmake --build /src/es-build -j4 && cp /src/es/emulationstation /artifacts/es/
COPY patches /src/ga36-patches
RUN cd /src/es && patch -p1 < /src/ga36-patches/0001-check-graphics-context.patch && \
    cmake --build /src/es-build -j4 && cp /src/es/emulationstation /artifacts/es/
FROM runtime
COPY --from=builder /artifacts/es /opt/emulationstation
COPY --from=builder /artifacts/cores /usr/local/lib/libretro
COPY source-lock.txt /usr/share/darkos-ga36/gaming-sources.txt
RUN ln -s /opt/emulationstation/emulationstation /usr/local/bin/emulationstation && \
    dpkg-query -W > /usr/share/darkos-ga36/packages.tsv
COPY --chmod=755 overlay /
RUN chmod 644 /etc/systemd/system/emulationstation.service /etc/emulationstation/es_systems.cfg /home/player/.emulationstation/es_settings.cfg /home/player/.config/retroarch/retroarch.cfg && chmod 755 /usr/local/bin/ga36-run-core && chmod 440 /etc/sudoers.d/ga36-power && \
    chown -R player:player /home/player && \
    mkdir -p /roms/bios /roms/saves /roms/states /roms/screenshots /roms/nes /roms/snes /roms/gb /roms/gba /roms/megadrive /roms/psx /roms/mastersystem /roms/gamegear /roms/gbc /roms/nds && \
    systemctl enable emulationstation.service && visudo -cf /etc/sudoers.d/ga36-power
RUN chmod 644 /etc/retroarch/ga36/*.cfg

RUN chmod 755 /usr/local/bin/ga36-measure-run
