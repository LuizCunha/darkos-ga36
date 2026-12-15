# GA36 panel2 • v0.9 Beta 4 • Nintendo DS

Imagem pessoal com BIOS, mantida fora do Git. SHA-256 em SHA256SUMS. Sem acesso ao cartão nesta etapa.

## Teste no aparelho

Preservar jogos e saves antes da gravação. Após a expansão, colocar o jogo em nds e criar DESEMPENHO.txt na raiz da partição de jogos para registrar tempos, temperatura, CPU, apresentações e recuperações ALSA. Usar o mesmo trecho de SoulSilver por três minutos com brilho constante. R3 alterna telas, analógico direito move a caneta e R2 toca. FN + Start sai.

O marcador FPS-NDS.TXT vem ativo. A cada dois segundos o núcleo solicita a exibição de DS Hz (chamadas de emulação por segundo) e FPS (buffers novos enviados ao frontend por segundo, inclusive imagens que o próprio jogo repete). O painel tem alvo independente de 60 Hz via 60HZ-NDS.TXT. Para estimar a frequência efetiva usar sequence_steps e o intervalo de tempo do relatório de apresentação. Renomear FPS-NDS.TXT para ocultar o contador. Demais marcadores opcionais na raiz, com efeito na próxima partida.

| Arquivo | Função |
|---|---|
| NDS-1.TXT a NDS-4.TXT | Selecionar somente um para comparar threads de rasterização. Padrão 2. |
| NDS-FULL.TXT | Desligar o descarte adaptativo para comparar fluidez e ritmo de áudio. |
| NDS-JIT12.TXT | Retornar a blocos de 12 instruções caso haja regressão com 24. |
| NDS-ECO.TXT | Não solicitar o governador performance durante o DS. |

## Mudanças e limitações

DeSmuME 2015, revisão 422b688009ccb9f2917c086a8fe79c8cecb030ae. Recompilação Cortex-A7 NEON VFPv4 com -O3. JIT de 24 instruções, distribuição de linhas por módulo quando há 3 threads, áudio sincronizado com controle de taxa e latência solicitada de 128 ms. Descarte fixo zerado. O controlador considera atrasos e avisos do buffer quando disponíveis. Limite de dois descartes consecutivos. Após amostrar seis descartes e pelo menos seis desenhos, suspende o descarte por 240 ciclos se o ganho médio não atingir 0,7 ms. Essa estimativa inclui a espera do frontend.

O serviço verifica o processo RetroArch com o núcleo DS e solicita performance no policy0 dentro dos limites originais. Restaura o governador anterior ao sair, com falha de leitura do sensor ou a partir de 75 °C. Retoma abaixo de 65 °C após uma suspensão. Sem overclock, ajuste de tensão ou mudanças nos limites térmicos do kernel. Monitoramento de energia por sistema permanece a cada 5 s. Maior consumo e calor são possíveis.

O executável drastic/bin/drastic local é AArch64 e requer ld-linux-aarch64.so.1. O GA36 usa ARMv7 de 32 bits. O [módulo do RetroPie](https://raw.githubusercontent.com/RetroPie/RetroPie-Setup/master/scriptmodules/emulators/drastic.sh) identifica a alternativa proprietária como experimental, exclui Mali e prevê X11 para KMS. Sem execução de DraStic ou redistribuição nesta imagem.

## Reproduzir e validar

Em diretório vazio executar o script gaming/build-nds94.sh de board/ga36 com Bash. Nesta montagem foi utilizado clone local da mesma revisão. Com a árvore compilada em /home/lcunha/ga36-build/beta94, executar na raiz do projeto com um destino novo.

    b=/home/lcunha/ga36-build/beta94
    bash board/ga36/gaming/tests/bench94.sh "$b"
    python3 board/ga36/image/build-beta09.py --beta4 "$b/ds/desmume" "$b/../beta93/base.img" beta4.img
    bash board/ga36/gaming/tests/check-beta93.sh beta4.img

synthetic.json registra janelas completas de 2 s de 600 ciclos em QEMU ARM, programa sintético sem carga 3D representativa, áudio e vídeo nulos. baseline identifica o primeiro algoritmo experimental desta Beta 4 e test o algoritmo final. safe combina JIT 12 e descarte desativado. Com duas threads houve 48,43 ciclos/s em ambos e a emissão passou de 22,35 para 46,94 buffers/s. O perfil safe final atingiu 48,60 em ambos. A diferença entre uma e quatro threads não determina o melhor perfil físico. Não extrapolar para jogos reais. Falta validar a tela, a carga gráfica, o áudio real, a restauração de CPU e o custo energético no GA36.

Testes de política com arquivos sintéticos e de ritmo com C++ ARM, regressões dos controles, energia e alarmes, dez sistemas, abertura sintética NES e DS em .nds e ZIP, ext4, FAT32 e hashes completos aprovados. Windows de 29,58 para 29,49 GiB livres e Ubuntu 795 GiB antes e depois. Limpeza dos temporários, objetos, montagem intermediária e imagem Windows substituída após validação por hash. Mantidos arquivos de compilação necessários, fonte, núcleo e registros.
