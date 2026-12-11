GA36: brilho, bateria, saída de áudio e português.
Build Docker: usar board/ga36 como contexto e runtime/Dockerfile como receita.
Preserva patch de contexto gráfico, reaplica identificação da bateria pelo
type=Battery e adiciona ajustes de interface. Build usado e testes em docs.
Fonte ES fixado em 644e5a834cba571293ecaa8f187a33967f385e7c.

Brilho: sysfs diretamente, mínimo um nível aceso, menu em passos de 10%.
Leitura inválida retorna indisponível. Persistência usa systemd-backlight.
Bateria: porcentagem/status corretos; Full não equivale a Charging; aviso
no frontend ao chegar a 15% ou menos sem carga, rearmado em 20%/carregando.
Não há aviso sobreposto a jogos nem desligamento forçado por este patch.
Fones: saída manual no menu de som, pois DTS não expõe detecção do conector.
Volume/saída são armazenados por ga36-audio no desligamento normal.
Português: catálogo pt preservado e complementado; mensagens sem jogos e
configuração inválida traduzidas, rótulos novos e menus principais revisados.
RetroArch permanece user_language=7 (português brasileiro).
Validação física de brilho, bateria, fones e persistência ainda necessária.
