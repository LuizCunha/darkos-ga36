FROM darkos-ga36:gaming-prototype AS fatresize-builder
RUN apt-get update && apt-get install -y --no-install-recommends build-essential pkg-config patch libparted-dev && rm -rf /var/lib/apt/lists/*
COPY fatresize /src/fatresize
RUN sh /src/fatresize/build.sh /usr/local/sbin/ga36-fatresize

FROM darkos-ga36:gaming-prototype
RUN apt-get update && apt-get install -y --no-install-recommends libparted-fs-resize0t64 python3 && rm -rf /var/lib/apt/lists/*
COPY --from=fatresize-builder /usr/local/sbin/ga36-fatresize /usr/local/sbin/ga36-fatresize
COPY fatresize /usr/share/darkos-ga36/sources/fatresize
COPY --chmod=755 overlay /
RUN chmod 644 /etc/systemd/system/ga36-expand-roms.service /etc/systemd/system/ga36-diagnostics.service && \
    systemctl enable ga36-expand-roms.service ga36-diagnostics.service && \
    dpkg-query -W > /usr/share/darkos-ga36/packages.tsv
