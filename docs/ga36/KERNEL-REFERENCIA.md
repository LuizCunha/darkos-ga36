# Kernel de referência GA36 compilado

Compilação concluída em 09/12/2026. Kernels de referência goodluckOS; não constituem uma imagem dArkOS-GA36 completa nem foram testados no console.

Fontes: goodluckOS 4598a3f911a5db88f2579b317db30e7d1064ebec; Linux v7.2.9, commit 5fce161649b4d779d1b76d9fcd52dc77779774b8.

## Resultado

Gerados android_boot_a33_panel1.img e android_boot_a33_panel2.img, cada um com 6297600 bytes. O build original também exportou variantes A23, preservadas como referência e não destinadas ao aparelho A33 identificado.

Cabeçalhos Android, assinatura zImage, tamanho e integridade dos DTBs anexados validados. Modelos/compatíveis dos DTBs conferidos. Configurações ARM, painel JD9366, gamepad GA36MB, ext4, devtmpfs e Lima presentes. SHA-256 conferido após copiar os nove arquivos de saída para o laboratório Windows.

## Correção necessária

O primeiro build compilou o kernel básico, mas falhou em git apply. Os patches contêm CRLF no próprio commit de origem, inclusive na exportação via git archive. Na cópia de build, as quebras de linha dos arquivos .patch foram normalizadas para LF, sem modificar sua lógica. git apply --check passou para o patch USB e a aplicação de todos os patches no build concluiu.

A compilação foi limitada a oito tarefas simultâneas. O clone goodluckOS permaneceu sem alterações. As fontes do contexto final foram exportadas do commit Git.

## Aviso a revisar

O driver jd9366-ga36mbv1-2.c ignora o retorno de regulator_enable na linha 628. Aviso de compilação, não erro fatal; comportamento de energia ainda depende de análise e teste no alvo.

## Localização

Artefatos Windows: C:\Users\Luiz Henrique\Desktop\projeto_firmware\ga36-lab\build\kernel-reference-20261209
Contexto e cache de trabalho Linux: /home/lcunha/ga36-build/kernel-4598a3f-20261208-213850
Log concluído: build-git-source.log; inventário: validation.json; hashes: SHA256SUMS.

## Próximo marco

Criar rootfs Debian armhf dedicado e validar a inicialização do userspace. Ainda falta definir o perfil do painel e integrar o layout da imagem. Nenhuma imagem foi gravada em cartão, e o backup original não foi modificado.

O Docker precisou novamente de recuperação da pasta temporária de sockets. A correção permitiu o build, mas não demonstra solução definitiva para a falha recorrente de inicialização do Docker Desktop.
