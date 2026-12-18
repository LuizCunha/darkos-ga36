# Limpeza do projeto GA36

Em toda iteração que gerar arquivos, conferir o espaço antes e depois. Inventariar os temporários criados e limpar os descartáveis ao finalizar, inclusive em caso de falha. Conferir o Windows e o Ubuntu quando usados. Remover apenas artefatos identificados do projeto, incluindo cópias de montagem e volumes sintéticos sem uso. Evitar limpeza global do Docker e de outros projetos.

Manter a última imagem verificada para o Rufus até validar a substituta. Usar board/ga36/image/cleanup-ga36.ps1 com -Keep e -Old relativos a ga36-lab\images e -KeepHash e -OldHash dos manifestos SHA-256. Sem -Apply apenas verifica. Usar -Apply para excluir a versão substituída. Verificar também as cópias obsoletas no Ubuntu antes de excluí-las.

Preservar o cartão, backup original, jogos, partidas, logs, relatórios, fontes e dependências de montagem ainda necessárias. Registrar a limpeza, o espaço livre e eventuais pendências no Git junto à etapa.

A limpeza dos artefatos descartáveis do projeto deve excluí-los diretamente, sem usar a Lixeira do Windows ou do Ubuntu. Não esvaziar lixeiras globais.
