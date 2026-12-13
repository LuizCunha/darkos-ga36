# v0.8 Beta 2 • GA36-MB V1.2 panel2

![Abertura](splash.png)

Imagem pessoal com BIOS, mantida fora do Git. Para reproduzir no Ubuntu com gzip GNU, compilador ARM hard-float, QEMU, debugfs, dosfstools e mtools, executar na raiz do projeto com destino novo em disco local.

    python3 board/ga36/image/build-beta2.py /home/lcunha/ga36-build/beta08-20261213/beta08.img beta2.img

A montagem exige a Beta 1 de SHA-256 conhecido. A linha forçada do kernel foi atualizada nas duas cópias internas do payload descompactado. O gzip resultante tem o mesmo comprimento, preservando os offsets e o DTB. O ID SHA-1 Android foi recalculado. Não houve recompilação integral do Linux. O kernel passa a detectar o sistema de arquivos raiz automaticamente. A receita Docker também contém os novos argumentos. O systemd suprime status no console e mantém o diário. O logo R36S anterior ao Linux pode permanecer.

A abertura usa fb0 sem espera fixa, com suporte a quatro formatos de pixel e tempo limite de três segundos. O serviço é opcional. O catálogo pt da Beta 1 já tinha a correção de JEU e JEUX. A Beta 2 também uniformiza o catálogo br. A montagem confere o idioma pt e as duas formas do contador nos dois arquivos.

## Verificação

- Testes ARM em QEMU do padrão diagnóstico e da abertura, cobrindo RGB565, RGB888, XRGB8888, BGRA8888, limites e deslocamentos.
- Leitura de volta dos arquivos e link do serviço, e2fsck -fn, fsck.vfat -n e verificação SHA-256 da imagem de 4 GiB no Ubuntu e Windows. O hash desta montagem está em SHA256SUMS.

## Teste no GA36-MB V1.2 em 13/12/2026

O usuário confirmou que nenhum texto do Linux apareceu, a nova abertura foi exibida corretamente, o EmulationStation iniciou normalmente e o contador de jogos apareceu em português.

A segunda inicialização pareceu um pouco mais rápida. Sem tempos registrados nesta rodada, não há comparação quantitativa com os 19,70 s da Beta 1 até o início do serviço ES. O relato não distingue singular e plural nem descreve o desligamento.

## Limpeza

Windows passou de 33,38 para 34,74 GiB livres. O script cleanup-ga36.ps1 conferiu os dois hashes e removeu a cópia Windows substituída de 4 GiB. Ubuntu com 799 GiB livres antes e depois. Base Beta 1 preservada para montagem. Removidos os arquivos temporários de partições, testes ARM e preparação. Cartão e backup original ficaram intactos.
