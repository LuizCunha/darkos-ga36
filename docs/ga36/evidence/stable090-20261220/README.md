# Verificação da Stable v0.9.0

Imagem pessoal de 4.294.967.296 bytes. [SHA-256](SHA256SUMS). Base RC1 com SHA-256 d95231223ad604c9ee9efcacd6d3a9a0de6de13432854c715184d4e1d4abf38c.

1. build-stable090.py recebeu a IMG RC1 e o caminho de saída. Verificou a base, preservou o boot e atualizou identificação, instruções e três scripts. O marcador DESEMPENHO.txt foi removido. e2fsck -fn e fsck.fat -n passaram. A releitura integral confirmou a soma.
2. check-stable090.py passou nas 11 entradas, diretórios, binários ARM32, configuração do DraStic, bibliotecas de vídeo, scripts e marcadores de 60 Hz. Um executável simulado confirmou ALSA, GA36_PANEL=60 e a criação de log somente com o marcador.
3. A [medição física da RC1](../rc091-test-20261220/README.md) registrou 59,975 Hz. A Stable foi verificada em arquivo. Não houve nova medição física nem acesso ao cartão.
4. cleanup-ga36.ps1 em simulação e com -Apply confirmou os dois hashes e excluiu permanentemente a IMG RC1. Removidos os temporários do Ubuntu em ga36-build/stable090, incluindo cópia ext4, sysroot e ambiente de teste. Preservados backup, jogos e registros. Espaço livre no Windows antes da etapa e após limpeza de 133884813312 e 133723414528 bytes respectivamente. Ubuntu com 39 GiB livres antes e depois.
