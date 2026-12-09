GA36 — expansão e diagnósticos experimentais

A expansão localiza o disco que contém /, exige a partição root 1 ext4 no
layout GA36 e a partição 2 FAT32 EASYROMS. Recusa partições extras,
redução de tamanho e volumes montados. Salva o MBR original em
/var/lib/darkos-ga36/mbr-before-expand.bin. Executa fsck.vfat -n antes/depois;
não repara automaticamente um volume danificado. Reserva menos de 2 MiB
no final do FAT para acomodar arredondamento do libparted.

O serviço é exigido por roms.mount. A entrada EASYROMS no fstab usa pass=0,
pois a verificação é feita pelo próprio serviço para não concorrer com o resize.
Falha na expansão impede a montagem dependente. Não há timeout que interrompa
um redimensionamento demorado. Interrupção de energia durante o resize NÃO
é transacional; falhas com FAT danificado exigem análise antes de continuar.
Apenas o planejamento de repetição foi testado, não recuperação de falta de energia.

Diagnósticos: /usr/local/sbin/ga36-diagnostics (root).
Guarda cinco relatórios em /var/log/ga36/boot-1.txt até boot-5.txt.
Exporta o mais recente para /roms/diagnosticos/ultimo-boot.txt somente se
EASYROMS estiver montada. Inclui kernel, journal, input, ALSA, DRM,
brilho e bateria. Não captura teclas nem copia ROMs, saves ou credenciais.
Logs podem conter caminhos e identificadores do dispositivo.

Testes: tests/test-expand.py usa arquivos regulares, nunca dispositivos.
Requer python3, parted, dosfstools, mtools e fatresize. Há Dockerfile.test
ARM32 para repetir o teste com as ferramentas Debian da imagem.
tests/check-integration.sh valida unidades em container, sintaxe, recusa
ante raiz incompatível, retenção e bloqueio de exportação sem montagem.

PASS: Ubuntu nativo e Debian ARM32 emulado, crescimento 4 GiB -> 6 GiB de
imagem virtual, FAT32 1.875 GiB -> ~3.875 GiB, hash do save preservado,
fsck limpo, quatro layouts inválidos recusados, boot/root preservados.
A unidade foi validada estaticamente; ainda não houve boot no GA36.
Atualização da tabela no kernel com root montada e hardware continuam pendentes.

Reproduzir camada:
 docker buildx build --platform linux/arm/v7 --load -t darkos-ga36:integration-prototype .
 docker buildx build --platform linux/arm/v7 --load -f Dockerfile.test -t darkos-ga36:integration-test .

Base: darkos-ga36:gaming-prototype preparada neste laboratório.
Nenhum disco físico foi acessado para escrita. Backup original preservado.