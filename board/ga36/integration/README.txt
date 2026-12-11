GA36 — expansão e diagnósticos experimentais

A expansão localiza o disco que contém /, exige a partição root 1 ext4 no
layout GA36 e a partição 2 FAT32 EASYROMS. Recusa partições extras,
redução de tamanho e volumes montados. Salva o MBR original em
/var/lib/darkos-ga36/mbr-before-expand.bin. Executa fsck.vfat -n antes/depois;
não repara automaticamente um volume danificado. A única exceção é a
normalização estrita do contador FSInfo após diagnóstico isolado e validação
dos setores; veja docs/ga36/CORRECAO-FSINFO-20261210.txt. Reserva menos de 2 MiB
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

Testes atuais (10/12/2026):
 tests/test-expand.py: valida layouts, preservação do MBR e repetição.
 tests/test-expand64.py: geometria exata do cartão de 62.534.975.488 bytes,
 em arquivo esparso. Requer Python3, dosfstools, mtools e ga36-fatresize.
 --repo aponta para a raiz deste repositório; --work-dir para pasta de testes;
 --resizer recebe o comando nativo ou QEMU com as bibliotecas ARM do rootfs.
 tests/test-resizer-rejections.py verifica recusa sem escrita de operações
 inseguras e fsck ARM. --report é o JSON produzido pelo teste de 64 GB,
 --arm-root a raiz extraída ARM e --output o JSON de resultado.
 tests/check-integration.sh valida unidades e diagnósticos em container.

PASS em QEMU ARM32: FAT32 1,875 GiB -> 60.252.225.536 bytes, hashes de
saves/jogo sintéticos preservados, nomes longos/subpastas, nova escrita,
fsck nativo/ARM limpo. MBR preservado exceto tamanho de p2; sentinelas de
boot/root intactas. Código, licença e patch do redimensionador em fatresize/.
O wrapper cresce só FAT32 dentro de p2 e não grava a tabela de partições.
A rotina Python altera apenas o campo de tamanho de p2 após validar o MBR.

O primeiro boot físico ocorreu, mas falhou no redimensionador anterior.
A correção ainda exige nova imagem e teste no aparelho; atualização da
tabela no kernel e recuperação após falta de energia não foram simuladas.
Relatório: docs/ga36/CORRECAO-EXPANSAO-64GB-20261210.txt.

Reproduzir camada:
 docker buildx build --platform linux/arm/v7 --load -t darkos-ga36:integration-prototype .
 docker buildx build --platform linux/arm/v7 --load -f Dockerfile.test -t darkos-ga36:integration-test .

Base: darkos-ga36:gaming-prototype preparada neste laboratório.
Nenhum disco físico foi acessado para escrita. Backup original preservado.