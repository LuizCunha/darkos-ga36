FROM darkos-ga36:controls-prototype
RUN apt-get update && apt-get install -y --no-install-recommends kbd && rm -rf /var/lib/apt/lists/* && \
    useradd --create-home --shell /bin/bash recovery
RUN --mount=type=secret,id=recovery_password_hash,required=true \
    usermod --password "$(cat /run/secrets/recovery_password_hash)" recovery
COPY --chmod=755 overlay /
RUN chmod 644 /etc/systemd/system/emulationstation.service.d/recovery.conf \
    /etc/systemd/system/ga36-recovery-console.service /etc/systemd/system/ga36-recovery-select.service /etc/profile.d/ga36-recovery.sh && \
    chmod 440 /etc/sudoers.d/ga36-recovery && visudo -cf /etc/sudoers.d/ga36-recovery && \
    systemctl enable getty@tty2.service ga36-recovery-select.service && \
    dpkg-query -W > /usr/share/darkos-ga36/packages.tsv
