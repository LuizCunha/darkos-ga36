FROM darkos-ga36:boot-review-prototype AS screen-builder
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev && rm -rf /var/lib/apt/lists/*
COPY ga36-screen-test.c /src/ga36-screen-test.c
RUN gcc -std=c11 -O2 -Wall -Wextra -Werror -D_FILE_OFFSET_BITS=64 -D_TIME_BITS=64 /src/ga36-screen-test.c -o /ga36-screen-test

FROM darkos-ga36:boot-review-prototype
RUN test -x /usr/local/sbin/ga36-fatresize && grep -q check_fat /usr/local/sbin/ga36-expand-roms
COPY --from=screen-builder /ga36-screen-test /usr/local/sbin/ga36-screen-test
COPY ga36-screen-test.c /usr/share/darkos-ga36/sources/ga36-screen-test.c
COPY --chmod=755 overlay /
RUN chmod 644 /etc/systemd/system/emulationstation.service.d/display.conf \
    /etc/systemd/system/ga36-recovery-select.service.d/display.conf \
    /etc/systemd/system/ga36-display-brightness.service && \
    chmod 644 /etc/systemd/system/ga36-screen-test.service /etc/systemd/system/ga36-recovery-console.service.d/visual-test.conf && \
    systemctl enable ga36-display-brightness.service ga36-screen-test.service
