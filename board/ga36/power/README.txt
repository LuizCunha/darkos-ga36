dArkOS-GA36 — brilho e bateria — 09/12/2026

Receita: darkos-ga36/board/ga36/power.
Base: audio-prototype; frontend recompilado a partir da etapa gaming-builder.
A base gaming-builder é criada com --target builder usando a receita gaming.

Descobertas a partir dos fontes locais:
- DTS goodluckOS define pwm-backlight com 11 entradas (índices 0..10).
- GA36 expõe bateria axp20x-battery, confirmada pelos scripts de referência.
- Frontend anterior buscava nomes com /bat, excluindo axp20x-battery.
- Comparação anterior marcava todo estado diferente de Discharging como carga.

Mudanças:
- Frontend identifica bateria pelo arquivo type=Battery.
- Só Charging ativa indicador de carregamento; Full não é carregamento ativo.
- Capacidade inválida ou ausente não é apresentada como porcentagem zero.
- Não usa o antigo override /tmp/battery.percent nessa versão GA36.
- Regra udev permite escrita no atributo brightness para o grupo video.
  player já pertence a esse grupo. Não dá acesso a outros atributos sysfs.
- ga36-power brightness [5..100] lê/ajusta brilho com quantização do hardware.
  Pelo menos um nível permanece ligado. Ex.: 5% solicitado equivale a 10%
  no hardware com dez níveis; não é possível granularidade maior por software.
- ga36-power battery retorna JSON; hardware ausente retorna available=false
  e valores null, sem simular bateria cheia ou descarregada.
- Os diagnósticos existentes já coletam os atributos sysfs relevantes.
- Componente systemd-backlight existente foi confirmado; sua restauração real
  ainda depende de boot no hardware.

Verificações executadas:
- Teste C++ ARM32 dos parsers usados pelo frontend: limites 0/100,
  capacidade inválida/vazia/fora de faixa e estados de carregamento.
- 3 testes Python ARM32 com arquivos temporários: brilho e limites,
  estados/capacidades de bateria e ausência de bateria.
- EmulationStation recompilado executou --help.
- udevadm verify: 1 regra aprovada, nenhuma falha.
- ga36-power battery no container retornou ausência de hardware corretamente.
- Montagem das imagens e validação completa de partições, hashes e gzip.

Comandos principais:
 docker buildx build --platform linux/arm/v7 --target builder --load -t darkos-ga36:gaming-builder <contexto gaming>
 docker buildx build --platform linux/arm/v7 --load -t darkos-ga36:power-prototype <board/ga36/power>
 docker run ... python3 - < test_power.py
 docker run ... emulationstation --help
 docker run ... udevadm verify /etc/udev/rules.d/70-ga36-backlight.rules
 bash work/build-power-image.sh

Imagens: projeto_firmware/ga36-lab/images/power-20261209.
Logs: projeto_firmware/ga36-lab/build/power-20261209.
Pendente: visibilidade do indicador na tela, permissões udev no boot,
variação real de brilho, precisão da porcentagem da bateria e persistência.
Não alteramos parâmetros de carregamento nem adicionamos desligamento automático
por bateria baixa. Não há mapeamento novo de botões físicos nesta etapa.
Nenhum cartão ou backup original alterado; sem commit ou push.