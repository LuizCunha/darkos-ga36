# Homologação do MVP do dArkOS-GA36

## Controle de brilho aprovado em 12/12/2026

O usuário confirmou no GA36-MB V1.2 com panel2 que consegue alterar o brilho da tela pelos menus do EmulationStation. O requisito de ajuste manual de brilho está concluído.

## Interface em português confirmada em 12/12/2026

O usuário confirmou os menus do EmulationStation em português e identificou a contagem de jogos em francês. A correção do catálogo pt passou nos testes com 1, 2 e 100 jogos. Conferir no aparelho após a próxima imagem. Em montagens incrementais a partir de imagens anteriores, incluir o catálogo corrigido em /opt/emulationstation/resources/locale/pt/emulationstation2.po.

## Analógicos e vídeo do SNES em 12/12/2026

ES registrou os eixos 0 a 3 e o RetroArch reconheceu o GA36-MB Gamepad na porta 1. A conversão do analógico esquerdo em direcional foi ativada nos perfis de GBA e SNES. Teste no aparelho pendente. A prévia anterior foi aceita e a sequência DRM mediu 59,975 Hz. A nova prévia dura 60 segundos.

## Testes físicos de 12/12/2026

Analógico confirmado em GBA e SNES. GB e Mega Drive testados sem falha relatada. Indicador de bateria plausível a 69%, precisão não aferida. Pendências de áudio no GBC e de entrada em partida no PSX. A prévia de 60 Hz aumentou as trocas por segundo e apresentou mais intervalos irregulares. Ver [medições](evidence/analog-test-20261212/README.md).

SNES em 60 Hz aprovado no teste curto pelo jogador, com imagem mais fluida e áudio perfeito nos dois modos. Estabilidade em sessão prolongada pendente.

## Rodada com SNES a 60 Hz contínuos

SNES validado por 30 minutos no jogo testado. GBC com melhora de áudio relatada. PSX com BIOS original entrou na corrida e salvou SRAM, mas o áudio continua picotado. NES segue sem teste físico registrado. Ver [resultados](evidence/full60-test-20261212/README.md).

## NES aprovado e PSX ainda no modo original

O jogador confirmou o NES. As sessões 6 a 9 terminaram normalmente, sem falhas de submissão DRM. O PSX carregou a BIOS e manteve o áudio picotado a 55,13 Hz. O arquivo 60HZ - PSX.TXT contém espaços e não ativa o modo de 60 Hz. Repetir com 60HZ-PSX.TXT. GBA atingiu 59,40 trocas/s a 59,97 Hz. Mega Drive permaneceu a 55,13 Hz. Nenhuma nova sessão de GBC. [Medições da rodada](evidence/psx-nes-20261212/stats.json).

Leitura sem escrita no cartão. Cópia temporária de 2 GiB removida após conferência. Logs preservados.

## PSX e GBC a 60 Hz em 13/12/2026

O jogador relatou melhora do áudio no retorno do teste de PSX. A sessão 11 carregou a BIOS, durou 3 min 43 s de conteúdo e confirmou 59,975 Hz. A apresentação passou de 55,014 para 59,837 trocas/s com 0,07% de intervalos irregulares em ambas as sessões. A medição de vídeo não comprova ausência de cortes de áudio. O perfil também muda a espera de apresentação.

GBC na sessão 12 passou de 46,124 para 56,990 trocas/s e de 19,47% para 5,22% de intervalos irregulares. A frequência foi 59,975 Hz. PSX e GBC salvaram SRAM. GB na sessão 10 manteve o modo original. As três sessões encerraram normalmente. [Medições](evidence/psx60-20261213/stats.json).

Cartão somente lido. Cópia temporária de 2 GiB removida após verificação. Logs locais preservados.

## PSX com buffer de 96 ms

[Comparação A/B](evidence/psx-ab-20261213/README.md). Recomenda-se A com VSync ligado pela maior regularidade de vídeo. Aproximadamente 0,45 recuperação ALSA por minuto em ambos os perfis. O jogador aprovou o modo A no Gran Turismo. Não percebeu cortes nem diferença de fluidez visual entre os modos. Em A, o som de fundo pareceu mais baixo e o áudio mais fluido. Manter o perfil padrão de 96 ms com VSync e 60 Hz para esse jogo.

## v0.8 Beta 1 em teste

[Relatório de inicialização e recuperação](evidence/beta08-20261213/README.md). Testes virtuais aprovados. Validação física de Reset e duração dos boots seguintes à expansão ainda pendentes. Coleta de partidas opcional, com perfis diários de 60 Hz independentes.

## Retorno físico da Beta 1

A recuperação FAT32 após Reset foi verificada duas vezes no aparelho, com montagem e início do serviço ES. O último retorno também confirmou a seleção do painel e o desligamento limpo. Medição de boot normal sem reparo ainda pendente. [Comparação de tempos](evidence/beta1-test-20261213/README.md).
## Validação física da Beta 2

O usuário confirmou a abertura personalizada sem textos do Linux, a entrada normal no EmulationStation e a contagem de jogos em português. A segunda inicialização pareceu um pouco mais rápida. [Teste da Beta 2](evidence/beta2-20261213/README.md).

A [medição da Beta 1](evidence/beta1-normal-20261213/README.md) registrou 19,70 s até iniciar o serviço ES em uma partida normal. A Beta 2 ainda não tem medição equivalente.
