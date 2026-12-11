FROM darkos-ga36:gaming-builder AS builder
COPY gaming/patches/0001-check-graphics-context.patch /tmp/graphics-context.patch
COPY power /tmp/ga36-power
COPY runtime/Ga36Hardware.h /src/es/es-core/src/Ga36Hardware.h
COPY runtime/patch-runtime.py /tmp/patch-runtime.py
COPY runtime/normalize-catalog.py /tmp/normalize-catalog.py
RUN cd /src/es && patch -p1 < /tmp/graphics-context.patch && \
    cp /tmp/ga36-power/Ga36Power.h /src/es/es-core/src/Ga36Power.h && \
    python3 /tmp/ga36-power/patch_frontend.py && python3 /tmp/patch-runtime.py && \
    cmake --build /src/es-build -j4
