FROM darkos-ga36:gaming-prototype
RUN apt-get update && apt-get install -y --no-install-recommends fatresize python3 && rm -rf /var/lib/apt/lists/*
COPY --chmod=755 overlay /
RUN chmod 644 /etc/systemd/system/ga36-expand-roms.service /etc/systemd/system/ga36-diagnostics.service && \
    systemctl enable ga36-expand-roms.service ga36-diagnostics.service && \
    dpkg-query -W > /usr/share/darkos-ga36/packages.tsv
