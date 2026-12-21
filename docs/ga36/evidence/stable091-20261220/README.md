# Verificação v0.9.1

[Manual](../../v0.9.1/README.md) · [SHA-256](SHA256SUMS)

- Imagem local de 4.294.967.296 bytes, base 948bf36b5c3a1db2754d4de560be3915989a11e4251adcfc8ec6229bac2f4733. Releitura integral, e2fsck -fn e fsck.fat -n aprovados.
- check_image.py confirmou 11 perfis anteriores, binários, marcadores de 60 Hz, entrada de atualização, pasta updates, chave pública, permissões sudo configuradas e arquivos dos serviços. visudo ARM32 aprovou o fragmento. SHA-256 do PEM público c2a907490d50b40b1ed96c3583d1dfbe214987bbc794921b0f1f4680782b9c79.
- test_update.py passou em Linux com chave descartável. Verificados adulteração, caminhos, divergência da base, repetição, erro de escrita, interrupção, recuperação, monitoramento simulado do processo e preservação de dados.
- QEMU ARM32 com SDL virtual e controles simulados exercitou o menu. Em cópia isolada, a execução padrão de subprocessos no QEMU retornou 127 inclusive para openssl version. O teste com close_fds=False apenas no ambiente de teste passou com verificação OpenSSL, instalação sintética e restauração. A imagem usa os padrões do Python. Validação em aparelho de vídeo, comandos, sudo, reinicialização e recuperação real permanece pendente.
- cleanup-ga36.ps1 atualizado para aceitar versão com três números. Simulação e execução com hashes conferidos. IMG v0.9 removida permanentemente, assim como árvore ARM, ZIP, chave de teste, cópia Linux e temporários da compilação. Chave de produção preservada no Ubuntu. Windows livre antes e após a etapa em bytes 133747138560 e 133902192640. Ubuntu 39 GiB antes e depois. Cartão intocado.
