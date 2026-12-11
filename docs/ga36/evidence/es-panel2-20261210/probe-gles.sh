set -eu
ws='/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an'
out=/home/lcunha/ga36-build/es-fix-panel2-20261210
docker run --rm --network none --platform linux/arm/v7 -v "$ws/work:/work:ro" -v "$out:/out" darkos-ga36:gaming-builder sh -ec '
 gcc /work/probe-gles.c $(sdl2-config --cflags --libs) -lGLESv1_CM -o /out/probe-gles
 mkdir /tmp/runtime; chmod 700 /tmp/runtime
 set +e
 XDG_RUNTIME_DIR=/tmp/runtime SDL_VIDEODRIVER=offscreen LIBGL_ALWAYS_SOFTWARE=1 /out/probe-gles
 echo probe_exit=$?
' > "$out/probe-gles.log" 2>&1
cat "$out/probe-gles.log"
