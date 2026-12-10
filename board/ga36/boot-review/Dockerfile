FROM darkos-ga36:recovery-prototype
COPY --chmod=755 overlay /
RUN chmod 644 /etc/systemd/system/emulationstation.service.d/normal-exit.conf \
    /etc/systemd/system/ga36-recovery-console.service.d/shutdown-guard.conf
