# Beta 6.2 panel2 — segunda coleta de DraStic

Leitura exclusiva para diagnóstico sem escrita no cartão. EASYROMS saudável segundo Windows. Cópia Linux examinada com debugfs e e2fsck -fn. Resumo pelo report.py de ../nds962-20261219. 2.log idêntico à coleta anterior por SHA256. 1.log novo, FN+Start direto e restauração de schedutil. Valores por modo em segundos, apresentações/s, mediana por intervalo e correções. Excluir menu 800x480 da comparação.

Fotos 1, 2 (direita), 3. Pico espectral do verde numa linha horizontal em aproximadamente 127, 127,5 e 127,25 ciclos por largura fotografada (coordenadas de referência 2752x3669, x final exclusivo, x inicial/final/y 518/2220/850, 1358/2418/1100, 280/2099/520). Compatível com alternância de colunas em 256 pixels. Prévia limpa no menu nas fotos 4 e 5. Exemplo externo visualmente similar sem causalidade estabelecida.

LINHAS por 58,88 s sem marca GA36 upload nem correções. Verificar primeiro se SDL_UpdateTexture recebe a textura nas condições exigidas em drastic-video.h. Instrumentar também bloqueio/desbloqueio de textura e comparar RGB e alfa pares/ímpares antes e após escala. Suave e Inteiro caem em tela única, cenas e ordem diferentes impedem atribuir causa. 85 amostras do serviço 168 a 1200000 kHz, máximo 63,828 °C sem thermal_hold. Sem medida direta de áudio ou FPS únicos.

C livre 139391004672 antes e 139319246848 bytes depois, Ubuntu 39 GiB livres antes e depois. Excluídos permanentemente cópia ext4 de 2 GiB após verificar SHA256 e script temporário. Logs locais e imagem Rufus preservados.
