# Imagens de desenvolvimento GA36

assemble.py cria exclusivamente arquivos regulares em uma pasta nova sob --work-dir. Não abre discos ou cartões físicos. Executar no Linux como root para preservar proprietários do rootfs e os modos dos arquivos. Ferramentas necessárias: Python 3, tar, depmod, mkfs.ext4, e2fsck, mkfs.vfat, fsck.vfat, mmd, mcopy e parted.

Entradas: rootfs-armhf.tar produzido pela receita Debian; diretório de saída do kernel com android_boot_a33_panel{1,2}.img, kernel-modules.tar, kernel-release.txt e kernel_config.txt; cópia de 128 MiB do backup identificado. O hash dessa cópia é verificado e específico ao aparelho do projeto.

Exemplo (substituir somente pelos caminhos dos artefatos produzidos):

```sh
sudo python3 board/ga36/image/assemble.py \
  --rootfs /caminho/rootfs-armhf.tar \
  --kernel-dir /caminho/kernel/out \
  --stock-prefix /caminho/stock-first-128MiB.img \
  --work-dir /caminho/laboratorio
```

Layout experimental de 4 GiB: reserva inicial de 128 MiB, raiz ext4 de 2 GiB e jogos FAT32 de 1920 MiB. Novo MBR 55 AA; bytes 512 até 88080383 preservados da cópia; kernel Android no offset 88080384. O original não é alterado.

A raiz recebe o catálogo de módulos da mesma release, fstab e limite de 32 MiB para logs persistentes. Esta configuração tem os drivers compilados no kernel; o arquivo de módulos contém metadados, sem arquivos .ko.

As variantes diferem pelo perfil de painel. Não existe seleção automática. As contas ainda estão bloqueadas e não há frontend, emuladores, expansão automática ou teste físico. Não distribuir publicamente: as imagens contêm dados de boot extraídos do backup pessoal. São artefatos de laboratório, não uma release para instalação.

Logs, inventário de hashes e as verificações devem acompanhar cada execução. A receita não é bit a bit reproduzível: UUIDs, timestamps e pacotes APT podem variar.