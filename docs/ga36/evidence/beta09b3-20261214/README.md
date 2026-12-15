# GA36-MB V1.2 panel2 • v0.9 Beta 3

Imagem pessoal de 4 GiB com BIOS da base anterior. Manter fora do Git. SHA-256 em SHA256SUMS. A imagem não inclui jogos.

## Teste físico

Preservar saves antes da gravação. Aguardar a expansão no primeiro boot. Usar o mesmo jogo e trecho de NES da Beta 2 por alguns minutos. Anotar áudio e fluidez. Para medir quadros e recuperação de áudio, criar DESEMPENHO.txt na raiz da partição de jogos antes de iniciar. FN + Start sai. Verificar os dez degraus com FN + Volume, inclusive a descida desde 100%. A coleta de energia a cada 5 s independe do marcador de desempenho.

Para uma simulação opcional, com carga superior a 20%, renomear BATERIA-OFF.TXT para TESTE-BATERIA.TXT antes de ligar. Ficar 90 segundos no menu e 90 segundos no jogo. Os avisos TESTE representam 20%, 15%, 10% e 5%. A bateria real continua registrada. Ao chegar a 20% reais a demonstração é cancelada. Restaurar o nome original para desativar. Não é preciso descarregar o aparelho.

## Sistemas e sincronização

- NES e Nintendo DS usam 60HZ-NES.TXT e 60HZ-NDS.TXT, áudio sincronizado, VSync desligado e latência solicitada de 96 ms. Para comparação isolada de áudio no NES, criar NES-BASE.TXT mantendo o marcador de 60 Hz. Renomear o marcador de frequência desativa somente a solicitação de 60 Hz.
- SNES, GBA e GBC mantêm os perfis de áudio e marcadores de 60 Hz anteriores. PSX mantém o perfil A com VSync e 96 ms. GB, Mega Drive, Master System e Game Gear permanecem com o perfil anterior, sem impor 60 Hz a títulos de outras regiões. A identificação de sistema e a seleção de modo foram verificadas para os dez sistemas.
- Nintendo DS experimental em /roms/nds com .nds ou .NDS. Duas telas verticais, analógico direito para a caneta, R2 para tocar, JIT ARM e frameskip 1 para aliviar a carga. Saves e estados em subpastas nds. Núcleo DeSmuME 2015 do repositório libretro/desmume2015, revisão 422b688009ccb9f2917c086a8fe79c8cecb030ae. Licença e receita no sistema em /usr/share/darkos-ga36.

## Montagem e verificações

Compilar com board/ga36/gaming/build-nds.sh em diretório vazio do Ubuntu. A receita verifica o núcleo no empacotamento. Na raiz do repositório, com destino novo, usar os caminhos locais preservados.

    b=/home/lcunha/ga36-build/beta93
    python3 board/ga36/image/build-beta09.py --beta3 "$b/ds/desmume" "$b/base.img" beta3.img
    bash board/ga36/gaming/tests/check-beta93.sh beta3.img

Passaram e2fsck, fsck.vfat, leitura dos marcadores FAT, verificação do DTB e hashes completos no Windows e Ubuntu. O teste extraiu RetroArch, perfis e núcleos da imagem final. Com programas sintéticos, 60 quadros por sistema em ARM emulado, saída gráfica e sonora nula. Nestopia declarou 256 × 224 e 48 kHz. DeSmuME declarou 256 × 384 e 44,1 kHz. Ambos declararam 60 FPS. Isso não mede FPS físicos, emissão de áudio ou desempenho de jogos comerciais.

Testes dos dez níveis em arquivos simulados, alertas nos dois contextos com montagem tardia, isolamento da carga medida, recorte GLES e relatório de consumo aprovados. A primeira montagem foi descartada para adiar a detecção do marcador até a entrada no menu.

Limpeza de auxiliares, objetos de compilação, volumes de montagem, programas sintéticos e cópia Windows substituída após conferência por hash. Preservados fontes, núcleo, logs e base esparsa necessária de 1,2 GiB. Windows de 31,66 para 30,23 GiB livres, Ubuntu de 796 para 795 GiB. Sem acesso ao cartão.

## Retorno físico e correções posteriores à imagem

O usuário confirmou NES fluido e avisos de bateria visíveis. Relatou atraso no valor do brilho dentro dos jogos e ausência do DS no menu. A pasta nds tinha apenas um ZIP com um arquivo .nds de 128 MiB. O ES da imagem aceita apenas .nds e .NDS e oculta sistemas sem jogos reconhecidos. Leitura apenas do índice do arquivo. O conteúdo comercial não foi executado.

Um programa sintético em ZIP carregou por 60 quadros no RetroArch ARM e DeSmuME da imagem. O código para a próxima montagem aceita .zip e .ZIP. A versão gravada requer extrair o .nds em nds. O monitor passou a observar a publicação do ajuste via inotify, com consulta de 40 ms se indisponível. Vinte entregas em ARM emulado tiveram média de 1,25 ms e máximo de 3,81 ms até o canal de mensagens. Não inclui desenho ou fila do RetroArch. Cinco testes de indicadores passaram no Ubuntu e em ARM, assim como a simulação de bateria no Ubuntu. Teste físico das alterações pendente.

Sem nova montagem, gravação ou mudança do cartão. Temporários removidos. Ubuntu com 795 GiB livres antes e depois.
