# Beta 6.6 panel2 | DraStic

O usuário não ouviu cortes ou mudança de tom na 6.5, apesar das 23 recuperações em 463 s. Eventos de áudio não equivalem a cortes percebidos. Imagem pessoal a partir da 6.5 verificada, mesma compilação ARM32 de beta964-20261219. build966.py recebe imagem de base, diretório de release.so e arquivo final. KMS de 60 Hz inalterado. AUTO, TOTAL, ESTAVEL iniciais. FN + L1 curto troca ganho, longo troca latência. FN + R1 alterna perfil.

Abaixo de 1470 quadros de áudio a interpolação permite até 2,5% de extensão gradual. Acima disso permanece a regra de 6.5. Risco de variação de tom sob carga. A consulta ALSA tenta recuperar EPIPE imediatamente. Uma escrita normal com EPIPE permite um reenvio após recuperação. Contabilizar resgates inclusive preflight no total epipe. Observar late25, max_gap e max_write em milissegundos, boosted, preflight e replayed. Resumo de áudio a cada 30 s, vídeo a cada 10 s e KMS a cada 5 s. Comparar trechos de pelo menos três minutos no mesmo cenário, sem alterar ganho ou perfil.

audio966 testou EPIPE, recuperação falha e repetição limitada. Simulação determinística com 9000 pacotes e atrasos em pares teve 15 esvaziamentos na regra anterior e 8 na nova. Consumo em thread separada com mesma reserva também deu 8 e com um pacote extra inicial deu 7. O modelo usa os mesmos atrasos por construção e não mede escalonamento real. Mantida saída direta sem fila adicional. Passaram audio965 e audio966 com sanitizadores, ds964, pixels963 e test-video962.

QEMU ARM com ROM sintética, ALSA null, SDL software, GA36_PROBE e 3D paralelo desligado somente no simulador. Primeira tentativa expirou, segunda completou atalhos, modos e saída. Verificados ext4, FAT32, check-beta96.sh e SHA256 Windows. A cadência e a qualidade sonora precisam de validação no aparelho.

Sem acesso ao cartão. cleanup-ga36.ps1 conferiu hashes duas vezes e excluiu permanentemente a imagem 6.5. Removidos cópia Linux, bibliotecas e emulador extraídos, testes compilados, ROM sintética e configuração temporária. Preservados imagem 6.6, release.so e registros locais. C livre 135401119744 antes e 135281135616 bytes depois. Ubuntu 39 GiB livres antes e depois.
