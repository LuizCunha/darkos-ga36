# Integração Debian + kernel GA36 — 09/12/2026

Duas imagens experimentais montadas e verificadas em arquivo. Não testadas no console e ainda sem EmulationStation, emuladores, expansão automática ou provisionamento de login.

## Artefatos

Diretório Windows: C:\Users\Luiz Henrique\Desktop\projeto_firmware\ga36-lab\images\debian-integrated-20261209

- darkos-ga36-a33-panel1-EXPERIMENTAL.img.gz: 225280201 bytes; SHA-256 5fb7445ae423370f297f8478158152735a1f3a9ffcd93c8ea665328a8077346d.
- darkos-ga36-a33-panel2-EXPERIMENTAL.img.gz: 225280196 bytes; SHA-256 e8f7480c80f768283d897c0eacdc3edd789eeb44f73ad282eb0a434bdca744b5.
- Descomprimidas, cada imagem ocupa 4 GiB. Arquivos brutos e árvores Linux permanecem em /home/lcunha/ga36-build/image-debian-mdmb_4a7.

## Layout e conteúdo

Reserva de boot: 128 MiB. Raiz ext4: 2 GiB, label linux, início no setor 262144. Jogos FAT32: 1920 MiB, label EASYROMS, início no setor 4456448. MBR válido com 55 AA apenas nas imagens novas.

Bytes 512–88080383 foram copiados sem alterações da cópia de análise. O kernel Android começa no offset 88080384. Essa montagem segue o modelo do goodluckOS, sem comprovar ainda boot físico.

Raiz Debian armhf com systemd 257, locale pt_BR, ALSA, ferramentas de controles/DRM, Mesa Lima, libnss-systemd e libnss-myhostname. 273 entradas no inventário de pacotes. Pasta /roms configurada no fstab e diretórios das plataformas criados na FAT32; nenhum jogo ou BIOS incluído.

Kernel Linux 7.2.9-dirty com suporte adicional a autofs, atributos estendidos e ACLs de tmpfs/ext4, controle de PIDs e memória. O sufixo dirty indica os patches aplicados sobre o kernel de origem. Drivers e DTS de hardware não foram alterados. Catálogo de módulos correspondente incluído; esta configuração não produziu arquivos .ko externos.

Requisitos revisados contra a documentação oficial do systemd v257: https://github.com/systemd/systemd/blob/v257/README. A base já possuía os requisitos essenciais; os ajustes cobrem recursos adicionais de integração. Isso não valida todos os serviços possíveis.

## Testes executados

- Build kernel e rootfs: concluídos.
- Cabeçalhos Android, assinatura zImage e DTBs anexados: validados.
- rootfs: executáveis ELF32 ARM, locales, driver Lima e inventário de pacotes conferidos.
- e2fsck -fn e fsck.vfat -n: sem erros nas partições construídas.
- parted: limites e tipos das duas partições reconhecidos.
- systemd-analyze --man=no --root=/image verify multi-user.target systemd-udevd.service systemd-journald.service: código 0. Leitura em contêiner ARM32, sem executar systemd como PID1.
- Conteúdo integral das partições nas imagens: hashes iguais aos arquivos de partição originais.
- Região de boot preservada: hash igual à cópia de análise.
- Descompressão gzip: tamanho e hash iguais às imagens brutas.
- Hashes das cópias Windows conferidos após transferência.

## Pendências

Perfil de painel ainda não escolhido. Contas root/player permanecem bloqueadas; definir acesso de diagnóstico antes de qualquer teste físico. Inicialização completa, GPU real, controles, áudio, bateria e desligamento ainda não testados. Faltam frontend, emuladores e expansão de jogos. O aviso de retorno ignorado de regulator_enable no driver de tela permanece registrado.

As imagens contêm dados de boot do backup pessoal; ficam somente no laboratório, sem publicação. Backup original e cartões físicos permaneceram intactos. Fontes e documentação novas ainda sem commit/push.
