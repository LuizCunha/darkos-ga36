# dArkOS-GA36: especificação e plano inicial

Estado: hardware identificado; port ainda não implementado nem testado no console.

## Evidências locais

- dArkOS base: 2cdae6a4d7d26c001d048ec2c1324281996ccb22.
- goodluckOS: 4598a3f911a5db88f2579b317db30e7d1064ebec.
- A configuração extraída em modo de leitura do backup possui 39048 bytes, 78 seções, offset 20340736.
- SHA-256: 4bdfa6b7deacf59d821063accdd5bf7789c70d240dc695fffa3e16f2e83dba6c.
- Esse hash corresponde a GA36-MB A33 Rhododendron, SoC A33, supported=true em goodluckOS/docs/download.html.
- lcd0_para: driver jd9366_8inch, resolução 640x480, clock 30 MHz.
- O banco de hashes não identifica panel1 versus panel2. Perfil permanece pendente.
- Assinatura nos bytes 510–511 da imagem: C3 5A. Nenhuma correção aplicada.
- A revisão GA36-MB V1.2-20260416 foi informada pelo proprietário; não inferida do hash.
- Os três arquivos informados têm 15634268160 bytes. Igualdade integral não foi verificada; somente imgbkpp.img foi analisado.

## Arquitetura proposta

1. Preservar o bootloader original como referência local; compreender layout e parâmetros antes de montar imagem.
2. Usar kernel, DTS, driver JD9366, gamepad e correções de energia do goodluckOS fixado no commit acima.
3. Criar rootfs Debian Trixie armhf dedicado. O bootstrap_rootfs.sh original do dArkOS usa arm64; BUILD_ARMHF adiciona compatibilidade, não substitui a arquitetura principal.
4. Portar serviços, EmulationStation e RetroArch para armhf, com bibliotecas Debian e gráficos Mesa/Lima validados no alvo.
5. Criar imagem de arquivo para cartão único com sistema Linux e partição de jogos compatível com Windows; layout final depende da análise do boot original.
6. Implementar primeira inicialização, expansão de jogos, idioma pt-BR e desligamento seguro após validar kernel e layout.

## Ambiente e limites

Ubuntu WSL2 22.04.3, compilador armhf GCC 11.4, QEMU 6.2, Docker 27.2, Compose 2.29.2 e Buildx 0.16.2 verificados.
Programa C ARM32 estático compilado e executado via QEMU; contêiner Debian Trixie executou como armv7l/armhf, versão 13.8.
Compose do goodluckOS validado; campo version gera aviso de obsolescência sem impedir a validação.
README do dArkOS recomenda Ubuntu 24.04+ e declara WSL não suportado. O teste de contêiner não valida seu pipeline completo, chroot, montagem ou geração de imagem.
Compilações futuras devem usar armazenamento Linux para preservar permissões e links simbólicos. O clone Windows continua como referência e edição; planejar cópia de build com rastreabilidade.
Não executar make all, prepare.sh, scripts de flash ou de particionamento como atalho para o port.

## Backlog e critérios de aceite

| Etapa | Entrega | Critério |
|---|---|---|
| P0.1 | Identificação | Hash reconhecido, FEX legível; concluído para SoC, painel pendente |
| P0.2 | Layout original | Mapear boot, partições e offsets lendo o backup; documentar sem alterar original |
| P0.3 | Kernel de referência | Compilar A33 nos dois perfis, registrar fontes, configuração e hashes; artefatos não liberados para flash |
| P0.4 | Rootfs armhf | Bootstrap dedicado com assinaturas verificadas; dpkg reporta armhf; serviços mínimos testados |
| P0.5 | Primeiro boot | Inicialização no aparelho com logs e perfil correto; exige autorização separada para cartão físico |
| P0.6 | Hardware | Tela, botões, dois analógicos, áudio/volume, brilho e bateria funcionando |
| P0.7 | Frontend | EmulationStation em português, navegação e retorno dos emuladores |
| P0.8 | Emulação | NES, SNES, GB, GBA, Mega Drive e PS1: abrir, jogar, salvar e retornar; conteúdo fornecido pelo usuário |
| P0.9 | Armazenamento | Cartão único; jogos acessíveis no Windows; expansão automática idempotente |
| P0.10 | Energia | Desligamento seguro, teste de reinício e integridade após uso |
| P0.11 | Release MVP | Build documentado, hashes, licenças por componente e matriz de testes preenchida |

## Sequência de implementação

Primeiro fechar o layout do backup e reproduzir o kernel de referência. Em paralelo técnico, desenvolver o rootfs armhf separado do pipeline Rockchip. Integrar hardware antes de frontend e emuladores. Gerar imagem somente após fechar layout e perfil. A aceitação final depende de testes no console.

## Procedência e distribuição

Manter créditos e licenças dos arquivos reaproveitados; goodluckOS contém GPL-2.0 e dArkOS reúne componentes com licenças distintas. Revisar cada componente antes da distribuição. Não incluir backup, ROMs, BIOS ou dados pessoais no Git. Configuração binária extraída fica apenas no laboratório local.

## Fontes de código auditadas

- dArkOS: README.md, Makefile, bootstrap_rootfs.sh, prepare.sh, setup_partition.sh.
- goodluckOS: BUILD.md, kernel/Dockerfile, kernel/dts/, kernel/drivers/jd9366-ga36mbv1-2.c, kernel/patches/, rootfs/docker-compose.yml e docs/download.html.

O próximo marco é reproduzir o kernel A33 e documentar o layout do backup; não há imagem dArkOS-GA36 pronta para uso.