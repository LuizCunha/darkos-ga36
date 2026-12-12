# Teste físico do diagnóstico de vídeo do SNES

O usuário percebeu melhora de imagem e som. Comparação com as sessões anteriores de mesmo caminho de jogo em cadence-test-20261212. As cenas e durações podem variar.

| Sistema | Trocas/s antes | Agora | Intervalos de vários ciclos antes | Agora |
|---|---:|---:|---:|---:|
| SNES | 43,951 | 43,891 | 25,17% | 25,29% |
| GBA | 44,065 | 44,223 | 24,50% | 24,30% |

As sessões terminaram normalmente. Frequência estimada da sequência DRM de 55,1307 Hz. ALSA síncrono ativo, sem aviso explícito de esvaziamento de buffer. O erro do sequenciador MIDI persiste. Não houve gravação de áudio para avaliar qualidade.

No SNES, 24783 chamadas de vídeo sem duplicatas declaradas (60,182/s), 24784 chamadas EGL (59,988/s), 18074 pedidos DRM aceitos e todos concluídos (43,891/s). Zero erros EGL ou DRM. Média de 0,384 ms por troca EGL e nenhuma de 16 ms ou mais. Em 24782 retornos EGL a contagem de pedidos excedia a de conclusões processadas. Isso sugere uma troca anterior pendente ou evento ainda não consumido. Os intervalos agregados não provam a causa de cada omissão. As janelas diferem ligeiramente e incluem inicialização e transições.

Próximo experimento proposto no RetroArch para SNES com VSync desligado. Medir os retornos antecipados por troca pendente e testar o envio da imagem mais recente assim que o evento anterior for consumido. Preservar áudio, núcleo, GBA e painel. Comparar com o mesmo trecho e observar se a taxa se aproxima de 55 Hz sem afetar o som.

Executar analyze-pipeline.py com o diretório ga36-performance extraído. Diário e logs brutos preservados localmente. Removida apenas a cópia ext4 temporária de 2 GiB após validação. Nenhuma escrita no cartão.
