# Layout original GA36 — análise somente leitura

Arquivo de origem: imgbkpp.img, 15634268160 bytes. Não modificado.
Cópia de análise: primeiros 128 MiB, SHA-256 a3a5f56009ec6d6bad9c87b1fcabcd06a274886fe20a3e0483adeb6bf6bfb808.

A tabela principal contém assinatura C3 5A. As tabelas EBR e os setores de boot FAT consultados contêm 55 AA. A entrada estendida tipo 0x85 começa no setor 1, com EBRs nos setores 1–4. Os tipos 0x83 não bastam para inferir sistema de arquivos.

| Região | Offset em bytes | Tamanho em bytes | Evidência |
|---|---:|---:|---|
| Boot inicial | 8192 | Não delimitado | Assinatura eGON.BT0 em offset +4 |
| script.bin | 20340736 | 39048 | FEX válido; hash A33 Rhododendron |
| Tabelas Allwinner candidatas | 20971520 e três cópias a cada 16384 bytes | A validar | softw411 em offset +8; CRC ainda não validado |
| Partição primária 2 | 37748736 | 33554432 | FAT16 e setor de 512 bytes confirmados |
| Partição lógica 1 | 71303168 | 16777216 | Conteúdo inicia com CRC aparente e bootdelay=0; provável ambiente de boot |
| Partição lógica 2 | 88080384 | 33554432 | Android boot, nome sun8i, page size 2048 |
| Partição lógica 3 | 121634816 | 536870912 | Cabeçalho começa EB3C90/MTO04042; tipo exato ainda a validar |
| Partição lógica 4 | 658505728 | 1073762304 | Superbloco com magic ext 53ef; versão/features ainda a validar |
| Partição primária 1 | 1732268032 | 13900951040 | FAT32 e setor de 512 bytes confirmados |

Cabeçalho Android válido no offset 88080384: kernel 13164696 bytes, ramdisk 3040816 bytes, endereços 0x40008000 e 0x41000000. A cadeia EBR confirma que esse offset corresponde à partição lógica de boot.

A ocorrência ANDROID! em 20057576 está dentro de texto de programa, com campos incoerentes; não é outro cabeçalho de imagem válido. Outras assinaturas encontradas por busca também não equivalem automaticamente a partições.

Este mapa documenta o backup. Não é ainda o layout escolhido para o port Debian. O construtor goodluckOS de referência cria rootfs ext4 a partir de 128 MiB e HOME FAT32 a partir de 512 MiB; esse layout não deve ser confundido com o original acima.

Nenhuma partição montada, assinatura corrigida ou imagem gravada em dispositivo físico.
