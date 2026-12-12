# Prévia de 60 Hz no SNES da panel2

O RetroArch 1.20.0 pode abandonar a imagem se a troca anterior estiver pendente em gfx_ctx_drm_swap_buffers. A biblioteca ARM aguarda a disponibilidade do evento por até 10 ms antes da consulta do RetroArch. Não consome eventos e não muda a sincronização de áudio. A espera ainda pode afetar a fluidez ou o som. Medir no aparelho.

O modo é solicitado por drmModeSetCrtc no SNES com DESEMPENHO.txt. Preservamos Linux, boot, GBA, núcleo, 640x480, clock solicitado de 30 MHz e tempos verticais. Reduzimos apenas o intervalo horizontal anterior ao pulso de sincronismo de 280 para 196. A projeção baseada na sequência DRM anterior é 55,1307 × 1040 / 956 = 59,975 Hz. Com o clock nominal seriam 60,58 Hz. Aceitação pelo driver e estabilidade elétrica e visual ainda não verificadas. Não há garantia de 60 quadros distintos por segundo.

## Uso e recuperação

Salvar partidas antes de regravar. Manter DESEMPENHO.txt. PREVIA60.TXT vira TESTADO.TXT antes de abrir o primeiro jogo SNES. Se o modo for recusado, tenta o original. Após 30 segundos, na próxima solicitação de troca, reaplica o modo anterior. Se a prévia não registrar retorno, o supervisor solicita saída por SIGINT por volta de 46 segundos. Um travamento pode impedir essas ações. Se necessário sair com FN + Start ou desligar pelo Power. O boot permanece original. Não insistir se houver cintilação ou tela preta.

Jogar dois minutos, sair e comparar o período inicial com o seguinte. Repetir a prévia renomeando TESTADO.TXT para PREVIA60.TXT. Só após validar, renomear TESTADO.TXT para 60HZ.TXT para manter a tentativa durante jogos SNES. Remover ambos os marcadores de teste para voltar ao modo normal com espera limitada. Renomear também DESEMPENHO.txt para desligar toda a instrumentação e a espera.

Em flips.json, mode 1 indica solicitação aceita, 2 retorno aceito, -1 rejeição, -2 modo incompatível e -3 falha de restauração. Para mode 2 usar trial_steps dividido por trial.span_ns em segundos e comparar com (trial.count - 1) dividido pelo mesmo período. Analisar trial_gaps, waits, ready, wait_ns, temperatura e áudio. O total da sessão inclui ambos os modos.

## Reprodução

Executar compile-hz.py, test-hz.sh, check-hz.sh, check-duration.sh e build-hz.py no ambiente do laboratório com o nome de saída livre. Teste ARM com 90 quadros sintéticos e drivers nulos. Eventos simulados cobrem recusa, modo contínuo, restauração e tempo real de 30 segundos. Montagem incremental verifica binários, configurações, partições e prefixo de boot. Cópia Windows verificada por SHA-256, cópias anteriores removidas após verificação. Cartão não acessado.

Referências de implementação [RetroArch 1.20](https://github.com/libretro/RetroArch/blob/v1.20.0/gfx/drivers_context/drm_ctx.c), [TCON](https://github.com/gregkh/linux/blob/v7.2.9/drivers/gpu/drm/sun4i/sun4i_tcon.c) e [DSI](https://github.com/gregkh/linux/blob/v7.2.9/drivers/gpu/drm/sun4i/sun6i_mipi_dsi.c).
