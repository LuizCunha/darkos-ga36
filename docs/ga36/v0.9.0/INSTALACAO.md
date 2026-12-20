# Instalação em um microSD

1. Confirme a placa GA36-MB V1.2 e o painel 2. Copie jogos, BIOS, saves e states para o PC. A gravação apaga o cartão inteiro.
2. Compare o SHA-256 do arquivo IMG com [SHA256SUMS](../evidence/stable090-20261220/SHA256SUMS) usando Get-FileHash no PowerShell. Interrompa se houver diferença.
3. No Rufus, confira o dispositivo pela capacidade e selecione a IMG descompactada. Inicie e aguarde PRONTO. Recuse pedidos de formatação ou reparo do Windows. Ejete com segurança.
4. Insira no primeiro slot do console desligado. Ligue e aguarde o EmulationStation sem interromper. EASYROMS pode aparecer com 1,87 GiB antes da expansão. Uma biblioteca vazia pode exibir aviso de sistemas ausentes.
5. Desligue pelo menu ou com um toque curto no Power e aguarde o desligamento completo. No PC, copie seus jogos para as pastas nes, snes, gb, gbc, gba, megadrive, mastersystem, gamegear, psx ou nds em EASYROMS. Use arquivos .nds extraídos para DraStic. Restaure as partidas nas pastas correspondentes e ejete.

## Comandos

- Volume +/− ajusta o som. FN + Volume ajusta o brilho. FN + Start sai do jogo.
- No DraStic, L2 alterna entre uma e duas telas. R3 troca as telas, L3 abre o menu e R2 simula toque.
- FN + R1 alterna AUTO e CPU. FN + L1 curto muda o ganho. Segure para consultar o modo ESTÁVEL.
- Partidas do DraStic ficam em saves/drastic e estados em states/drastic. Evite Reset durante gravações.
