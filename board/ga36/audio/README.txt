dArkOS-GA36 — áudio experimental — 09/12/2026

Implementação em board/ga36/audio, sobre a camada integration-prototype.
Placa selecionada por nome ALSA GA36mbAudio, sem fallback para card 0.
Rotas de reprodução derivadas dos dados locais do goodluckOS, commit
4598a3f911a5db88f2579b317db30e7d1064ebec:
rootfs/board/my-device/rootfs-overlay/var/lib/alsa/asound.state
rootfs/board/my-device/rootfs-overlay/usr/local/bin/audio-output.sh
rootfs/board/my-device/rootfs-overlay/usr/local/bin/volstep.sh
Kernel: kernel/dts/ga36mb-a33.dtsi.

Primeira inicialização: muta Headphone, configura rotas e inicia em 30%.
Inicializações seguintes: restaura /var/lib/darkos-ga36/audio.state.
Desligamento via systemd: salva estado em temporário e renomeia.
A restauração ALSA padrão foi desabilitada para não competir com esse serviço.
EmulationStation usa AudioCard=hw:GA36mbAudio e AudioDevice=Headphone.
A seleção de alto-falante/fones é manual; não foi presumida detecção de conector.

Comandos disponíveis no sistema:
 ga36-audio status
 ga36-audio up
 ga36-audio down
 ga36-audio mute
 ga36-audio speaker
 ga36-audio headphones
 initialize e store são usados pelo serviço root.
Volume muda em passos de 5%, limitado entre 0% e 100%.
Mapeamento de botões físicos para esses comandos ainda não foi feito.
Não foi adicionado um seletor gráfico novo para fones/alto-falante.

Validação:
- 7 testes Python em ARM32 emulado com ALSA simulada: limites, saída,
  entrada inválida, controle ausente, rotas iniciais, estado salvo e placa ausente.
- aplay -L leu a configuração final sem erros no stderr.
- systemd-analyze verificou o serviço e sua ordem antes do frontend.
- Recusa real de inicialização no container sem GA36mbAudio, sem criar estado.
Uma configuração inicial de defaults ALSA tinha conflito de tipo; foi corrigida
para pcm.!default plug e ctl.!default hw com placa explícita.

Não testado: som no aparelho, volume acústico, fones, GPIO do amplificador,
aceitação das rotas pelo codec real, persistência durante desligamento físico.
Os testes simulados não substituem a validação do hardware.

Comandos realmente executados:
 docker buildx build --platform linux/arm/v7 --load -t darkos-ga36:audio-prototype .../board/ga36/audio
 docker run --rm -i --platform linux/arm/v7 darkos-ga36:audio-prototype python3 - < test_audio.py
 docker run ... systemd-analyze --man=no verify ga36-audio.service emulationstation.service
 docker run ... aplay -L (stderr final vazio)
 bash work/build-audio-image.sh: export, montagem, hashes, validação e cópia.

Imagens novas: projeto_firmware/ga36-lab/images/audio-20261209.
Logs e hashes: projeto_firmware/ga36-lab/build/audio-20261209.
As imagens anteriores permanecem preservadas. Nenhum cartão físico ou backup
original foi alterado. Alterações locais, sem commit ou push nesta etapa.