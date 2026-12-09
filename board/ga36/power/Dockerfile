FROM darkos-ga36:gaming-builder AS builder
COPY Ga36Power.h /src/es/es-core/src/Ga36Power.h
COPY patch_frontend.py /tmp/patch_frontend.py
COPY test_power.cpp /tmp/test_power.cpp
RUN python3 /tmp/patch_frontend.py && \
    g++ -std=c++11 -I/src/es/es-core/src /tmp/test_power.cpp -o /tmp/test-power && /tmp/test-power && \
    cmake --build /src/es-build -j4
FROM darkos-ga36:audio-prototype
COPY --from=builder /src/es/emulationstation /opt/emulationstation/emulationstation
COPY --chmod=755 overlay /
RUN chmod 644 /etc/udev/rules.d/70-ga36-backlight.rules
