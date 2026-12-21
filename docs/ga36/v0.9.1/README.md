# dArkOS-GA36 v0.9.1 — atualização incremental

GA36-MB V1.2 panel2. [Verificação](../evidence/stable091-20261220/README.md) e [SHA-256](../evidence/stable091-20261220/SHA256SUMS). Imagem pessoal com as mesmas [restrições de distribuição](../v0.9.0/LICENCAS.md).

## Primeira instalação

A v0.9 ainda precisa do Rufus para receber este atualizador. Antes de gravar, salve jogos, BIOS, configurações pessoais, saves e states em outro dispositivo. A gravação apaga todo o microSD. Confira a soma da IMG v0.9.1 e siga o [guia de instalação](../v0.9.0/INSTALACAO.md) usando o arquivo desta versão. Aguarde a expansão automática.

No EmulationStation, entre em Configurações e abra Atualizar sistema. Confira v0.9.1. Com updates vazia, A deve pedir um ZIP. Use B para voltar. Na primeira instalação ainda não há versão anterior para restaurar.

## Próximas versões

1. Coloque somente um ZIP assinado para sua versão na pasta updates de EASYROMS. Não descompacte. Ejete pelo Windows.
2. Ligue o aparelho com alimentação externa e abra Configurações → Atualizar sistema. A verifica assinatura, placa, versão e integridade dos arquivos novos e atuais. Confira a versão oferecida.
3. B cancela antes da instalação. START confirma e reinicia automaticamente. Aguarde o menu por pelo menos 30 segundos antes de desligar.
4. Confira a versão e a mensagem de conclusão no mesmo menu. Retire o ZIP usado antes de copiar outro.
5. Para desfazer a última atualização concluída, pressione X no atualizador e confirme com START. A restauração reinicia o aparelho. Há uma geração de backup na partição Linux.

O atualizador não modifica jogos, BIOS, partidas ou configurações do usuário. Uma base modificada será recusada se o arquivo alterado precisar ser substituído. Em caso de erro, verifique a versão exigida e obtenha novamente o pacote. Não use Reset durante a gravação.

## Alcance e recuperação

O ZIP de até 32 MiB usa entradas sem compressão, manifesto assinado com Ed25519 e SHA-256 por arquivo. A lista permitida cobre programas GA36, bibliotecas e núcleos selecionados. Kernel, partições, atualizador, chave, configurações e arquivos pessoais ficam fora do escopo. Mudanças estruturais podem exigir uma nova imagem.

Uma gravação interrompida gera restauração na próxima inicialização Linux. A primeira inicialização após a instalação exige que o processo do EmulationStation permaneça ativo por 25 segundos. Se falhar, o serviço restaura e reinicia. Isso não detecta travamento com processo vivo, falhas anteriores ao Linux ou dano físico no cartão. O backup interno não substitui cópias externas.

## Manutenção

Em board/ga36/update, execute python3 -B test_update.py como root em ambiente Linux isolado. Para criar pacotes use python3 pack.py CHAVE_PRIVADA VERSAO_BASE VERSAO_DESTINO ARVORE_BASE ALTERACOES SAIDA.zip. Use versões como v0.9.1 e v0.9.2. ALTERACOES deve conter somente os arquivos substituídos com caminhos relativos à raiz Linux. Preserve a chave de assinatura fora do Git e faça uma cópia segura offline.

O gerador board/ga36/image/build091.py recebe a IMG v0.9 original, chave pública PEM e caminho da nova IMG. check_image.py recebe as duas imagens na ordem de versão e a chave pública.
