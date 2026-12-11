FROM darkos-ga36:boot-review-prototype
RUN test -x /usr/local/sbin/ga36-fatresize && grep -q grow_partition /usr/local/sbin/ga36-expand-roms
COPY --chmod=755 overlay /
RUN chmod 644 /etc/systemd/system/emulationstation.service.d/display.conf \
    /etc/systemd/system/ga36-recovery-select.service.d/display.conf \
    /etc/systemd/system/ga36-display-brightness.service && \
    systemctl enable ga36-display-brightness.service
