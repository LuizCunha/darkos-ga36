# Beta 1 panel2 — inicialização normal

Em 13/12/2026 o usuário informou duas partidas sem Reset. A cópia Linux do cartão contém um único boot normal identificável (743678414b3243268578f544778cf4aa). A leitura individual dos quatro diários de sistema e a rotação de /var/log/ga36 mostram também a expansão e as duas recuperações já analisadas. Dado insuficiente para calcular média de duas partidas ou explicar a ausência do segundo registro.

| Marco em segundos | Anterior PSX | Beta 1 |
|---|---:|---:|
| Duração do serviço EASYROMS | 18,841 | 10,753 |
| Tela disponível | 27,896 | 19,616 |
| Serviço ES iniciado | 27,975 | 19,696 |
| Painel selecionado | 32,365 | 24,089 |

O serviço ES iniciou 8,279 s antes (29,6%). A redução de 8,088 s no serviço EASYROMS explica a maior parte do ganho. Uma verificação FAT em vez de duas, EASYROMS ready clean check_ms 8057, sem reparo. Desmontagem de /roms aos 94,163 s. Os marcos usam o relógio monotônico do kernel e excluem o bootloader. O instante do primeiro quadro do menu não foi medido.

Reprodução com boot-compare.py da pasta irmã beta1-test-20261213 sobre os diários short-monotonic da versão PSX e da Beta 1. Comparar o último elemento de cada grupo de boot.json. Leitura física sem escrita. Cópia temporária de 2 GiB verificada e removida.
