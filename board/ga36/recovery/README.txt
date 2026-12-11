GA36: recuperacao local autenticada

Conecte teclado USB/OTG e use Ctrl+Alt+F2. Usuario: recovery.
Login e sudo exigem senha. Consulte o arquivo recovery-credentials.txt nos
outputs do workspace Codex; ele fica fora do Git. Altere a senha com passwd.
Nao ha autologin, sudo sem senha nem servidor SSH.

Crie RECOVERY.txt vazio na raiz de EASYROMS para iniciar sem EmulationStation.
Remova o arquivo e reinicie para retornar ao modo normal. Se EASYROMS nao
montar ou /dev/dri/card0 faltar, o seletor tenta mostrar tty2. Apos tres
falhas da interface em 60 segundos, OnFailure solicita o console.
Travamento sem saida do processo nao e detectado. Tela, USB/OTG, troca de VT
e recuperacao durante boot ainda precisam de teste fisico. UART nao foi
configurada como acesso autenticado nesta etapa.

Comandos: ga36-recovery-status; sudo ga36-diagnostics; sudo journalctl -b;
sudo -i; sudo poweroff. Logs em /var/log/ga36 e, quando montada,
EASYROMS/diagnosticos.

Build sobre controls-prototype:
 docker buildx build --platform linux/arm/v7 --load --secret id=recovery_password_hash,src=/caminho/privado/password.hash -t darkos-ga36:recovery-prototype .
O segredo deve conter um hash SHA-512 crypt valido gerado fora do repositorio.
Nao usar ARG/ENV com senha nem incluir credenciais no contexto de build.

Validacao ARM32: visudo, sintaxe, grafo systemd, recusa de sudo sem senha e
sucesso com a senha gerada sem registra-la nos logs. A proposta inicial de
autologin administrativo foi rejeitada e nao foi aplicada.
As imagens contem boot pessoal e credenciais locais: nao publica-las.
Somente receitas e testes sem segredos entram no Git.
Atualização de 10/12/2026: aplicar board/ga36/display como camada final.
Ela substitui a checagem fixa de card0 por seleção do painel DSI e prepara
o brilho do primeiro boot. Ver display/README.txt e o relatório
docs/ga36/CORRECAO-DISPLAY-20261210.txt antes de gerar a próxima imagem.
