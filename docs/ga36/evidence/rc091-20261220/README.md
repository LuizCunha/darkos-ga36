# dArkOS-GA36 v0.9 Release Candidate 1 · GA36-MB V1.2 panel2

Imagem pessoal de 4 GiB derivada da Beta 6.6 verificada. Não redistribuir a imagem com BIOS e DraStic. Compilação ARM32 conforme beta964-20261219. build-rc091.py recebe a imagem base, pasta contendo release.so e caminho de saída. SHA256SUMS identifica a imagem e a biblioteca instalada.

DraStic aparece antes de DeSmuME no ES e recebe arquivos .nds extraídos. Perfil inicial AUTO, áudio ESTÁVEL fixo, ganho TOTAL, controle de 60 Hz preservado, frameskip desligado e 3D paralelo ligado. Contadores do DS ocultos. DESEMPENHO.txt mantido para a rodada de regressão. FN + R1 alterna AUTO e CPU, FN + L1 curto troca ganho e longo confirma ESTÁVEL. L2 alterna uma ou duas telas, R3 troca a tela, L3 abre o menu e FN + Start sai.

Testes locais de áudio, vídeo e DRM simulado aprovados. QEMU ARM com ROM sintética, áudio nulo, SDL software e 3D paralelo desligado somente no teste confirmou ganho, bloqueio do modo ESTÁVEL, CPU, troca de telas e saída simulada. e2fsck -fn, fsck.fat -n, check-beta96.sh e check-rc091.py aprovados. Comparação com Beta 6.6 confirmou os comandos, binários ARM e pastas das 11 entradas. Hash da imagem verificado também no Windows.

## Validação física pendente

1. Fazer backup dos jogos, BIOS pessoais, saves e states. Gravar a imagem e verificar expansão no primeiro boot e inicialização seguinte.
2. Conferir menus em português, volume, brilho, bateria e desligamento.
3. Rodar DraStic com AUTO e TOTAL por pelo menos cinco minutos, alternar telas e observar áudio, imagem e retorno ao ES. Conferir sequência DRM e recuperações nos logs.
4. Testar NES, SNES, GB, GBC, GBA, Mega Drive, Master System, Game Gear e PSX. Confirmar som, controles, gravação e retomada. Verificar DeSmuME como alternativa.

Sem acesso ao cartão. Após dupla verificação de hashes por cleanup-ga36.ps1, removida permanentemente a imagem Beta 6.6. Excluídas cópia ext4, bibliotecas e emulador extraídos, ROM sintética, configuração temporária e testes compilados. Preservados RC1, release.so e probe.log. C livre 134276411392 antes e 133963796480 bytes depois. Ubuntu 39 GiB livres antes e depois.
