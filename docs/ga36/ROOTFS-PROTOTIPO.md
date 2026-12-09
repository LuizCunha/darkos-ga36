# Debian ARM32 mínimo — marco concluído

Construído em 09/12/2026 para o projeto dArkOS-GA36. Sistema de arquivos experimental, ainda sem teste de boot com o kernel GA36 e sem imagem completa para cartão.

## Resultado

- Debian Trixie armhf, systemd 257.13-1~deb13u1, udev e D-Bus.
- Português do Brasil e fuso America/Sao_Paulo.
- ALSA, evtest, libinput, ferramentas DRM e driver Mesa Lima presentes.
- 271 entradas no inventário de pacotes.
- Arquivo rootfs-armhf.tar: 450438656 bytes (~429,6 MiB).
- SHA-256: d95089f4769dbb738faf7e409b815c42809a36fc176fc54fb42e2d1a9d6625b0.

## Validação

Executados em emulação ARM32: dpkg, consulta de versão do systemd, consulta de locales e auditoria dpkg sem pendências. O teste inicial chamou init --version, opção não suportada por esse modo de execução; corrigido para o executável systemd.

No arquivo exportado: executáveis bash, systemd e dpkg confirmados como ELF32 ARM; link init presente; Lima presente; locale pt_BR configurado; machine-id vazio; bloqueio temporário de inicialização de serviços removido; senhas root e player bloqueadas. Hash reconferido após copiar para Windows.

Isso não constitui teste de systemd como PID1 ou teste de áudio, GPU, controles ou energia no aparelho.

## Receita e procedência

Arquivos locais na branch develop: board/ga36/rootfs/Dockerfile, prototype-status.txt e build.sh.
Para repetir no Ubuntu: bash board/ga36/rootfs/build.sh.
O script cria uma pasta nova em ~/ga36-build e exporta o sistema. Precisa de Docker e execução ARM32 funcionando.
Imagem Debian base fixada no digest 8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0. Pacotes APT foram obtidos com verificação padrão de assinaturas; suas versões estão registradas, mas o repositório APT não está fixado em snapshot. Não é um build bit a bit reproduzível.
Imagem construída: sha256:cdcf722a007f2d7a648d1217f25c49eef84f9dbd5f9060b8fefe2ae6176ea14c.

## Recuperação de emulação

Os registros arm e qemu-arm existentes falharam com input/output error. Foram substituídos somente os registros ARM usando tonistiigi/binfmt fixado em sha256:400a4873b838d1b89194d982c45e5fb3cda4593fbfd7e08a02e76b03b21166f0. O teste dpkg --print-architecture voltou a retornar armhf. Essa configuração pode precisar de nova validação após reiniciar WSL/Docker.

## Localização e pendências

Artefato e registros: C:\Users\Luiz Henrique\Desktop\projeto_firmware\ga36-lab\build\rootfs-prototype-20261209.
Construção Linux: /home/lcunha/ga36-build/rootfs-20261209-074235.

Próximos passos: revisar requisitos systemd versus configuração do kernel; integrar módulos necessários; definir perfil do painel e provisionamento de acesso; adicionar frontend/emuladores; implementar partição de jogos e expansão; testar boot e desligamento no console.

O usuário player existe, sem senha utilizável, sem autologin e sem servidor SSH. Provisionar acesso antes do teste físico. O rootfs não inclui kernel nem módulos externos.

Nenhum backup ou cartão físico foi alterado. Arquivos novos permanecem locais, sem commit ou publicação.
