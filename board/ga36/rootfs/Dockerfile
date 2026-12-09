# Debian ARM32 userspace prototype; not a complete flashable firmware.
FROM debian:trixie-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0
ARG DEBIAN_FRONTEND=noninteractive
RUN test "$(dpkg --print-architecture)" = armhf && \
    printf '#!/bin/sh\nexit 101\n' > /usr/sbin/policy-rc.d && chmod 755 /usr/sbin/policy-rc.d && \
    apt-get update && apt-get install -y --no-install-recommends \
      systemd-sysv libnss-systemd libnss-myhostname udev kmod dbus locales ca-certificates \
      util-linux e2fsprogs dosfstools exfatprogs fdisk parted \
      iproute2 iputils-ping procps psmisc less nano \
      alsa-utils evtest libinput-tools libdrm-tests \
      libgl1-mesa-dri libegl-mesa0 libgbm1 libgles2 \
      sudo tzdata file && \
    rm -f /usr/sbin/policy-rc.d && \
    rm -rf /var/lib/apt/lists/*
RUN printf 'pt_BR.UTF-8 UTF-8\nen_US.UTF-8 UTF-8\n' > /etc/locale.gen && locale-gen && \
    printf 'LANG=pt_BR.UTF-8\n' > /etc/default/locale && \
    ln -snf /usr/share/zoneinfo/America/Sao_Paulo /etc/localtime && \
    printf 'America/Sao_Paulo\n' > /etc/timezone && \
    printf 'darkos-ga36\n' > /etc/hostname && \
    useradd --create-home --shell /bin/bash --groups audio,video,input,render player && \
    passwd -l root && passwd -l player && \
    mkdir -p /roms /usr/share/darkos-ga36 && \
    printf '# Root device supplied by kernel; games partition not yet integrated.\n' > /etc/fstab && \
    systemctl set-default multi-user.target && \
    truncate -s 0 /etc/machine-id && \
    rm -f /var/lib/dbus/machine-id && ln -s /etc/machine-id /var/lib/dbus/machine-id && \
    rm -f /var/lib/systemd/random-seed
COPY prototype-status.txt /usr/share/darkos-ga36/prototype-status.txt
RUN dpkg-query -W > /usr/share/darkos-ga36/packages.tsv && \
    test -x /sbin/init && test "$(dpkg --print-architecture)" = armhf
ENV LANG=pt_BR.UTF-8
CMD ["/bin/bash"]