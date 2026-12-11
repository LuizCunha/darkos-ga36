from pathlib import Path
import json, shutil
w=Path('/mnt/c/Users/Luiz Henrique/Documents/Codex/2026-12-08/referenced-chatgpt-conversation-this-is-an')
o=w/'outputs/third-boot-evidence'
r=Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/darkos-ga36')
e=r/'docs/ga36/evidence/third-boot-20261210'
e.mkdir(parents=True,exist_ok=True)
s=json.loads((o/'read-status.json').read_text(encoding='utf-8-sig'))
p=json.loads((o/'image-provenance.json').read_text())
assert s['state']=='complete' and s['bytes']==2147483648
assert p['repo_revision']=='62a4944d075cd24e741005edddb6dec71e9c06ef' and p['visual_test_enabled']
j=(o/'journal-all.txt').read_text()
patterns=['FSInfo free-count','expansion verified','visual-test-','brightness','display-selected','Permission denied','std::logic_error','basic_string','status=6/ABRT','Power key pressed short','Powering off','poweroff.target','Syncing filesystems']
(e/'journal-excerpts.txt').write_text('\n'.join(x for x in j.splitlines() if any(p in x for p in patterns))+'\n')
for name in ['expand-last.json','fsinfo-last-correction.json']:
    shutil.copyfile(o/'extracted/darkos-ga36'/name,e/name)
report={'date':'2026-12-10','root_copy_bytes':s['bytes'],'root_copy_sha256':s['sha256'].lower(),'flashed_source_revision':p['repo_revision'],'visual_test_enabled':True,'games_partition_bytes':60253274112,'physical_card_written_by_agent':False,'physical_pixel_output':'not observed by user','emulationstation':'three SIGABRT failures; basic_string construction from null','shutdown':'short Power press; poweroff target reached; syncing logged'}
(e/'report.json').write_text(json.dumps(report,indent=2)+'\n')
for name in ['read-ga36-root-third.ps1','extract-third-boot.sh','save-third-boot-diagnosis.py']:
    shutil.copyfile(w/'work'/name,e/name)
(r/'docs/ga36/DIAGNOSTICO-TERCEIRO-BOOT-20261210.txt').write_text('''Diagnóstico do terceiro boot — 10/12/2026

Relato: padrão visual não apareceu; tela preta iluminada por mais de cinco
minutos. Usuário desligou com toque curto no Power e conectou cartão ao PC.

Leitura: disco USB 1, serial 20240418000000, 62534975488 bytes.
Raiz: offset 134217728, tamanho 2147483648; cópia administrativa via
FileAccess.Read, destino novo. debugfs sem -w e journalctl ARM foram usados
somente sobre a cópia local. D:\\diagnosticos\\ultimo-boot.txt foi copiado.
Nenhuma gravação, reparação, formatação ou montagem Linux do cartão foi feita
pelo agente. A montagem automática do Windows não equivale a bloqueio físico
de escrita; não alegamos que o Windows jamais escreveu no volume.
Hash da cópia e revisão da imagem estão em evidence/third-boot-20261210.

Resultados confirmados:
1. A normalização do FSInfo funcionou no aparelho. Expansão verificada de
3932160 para 117682176 setores, partição de jogos com 60253274112 bytes.
FAT passou na checagem final e /roms foi montado. Este bloqueio foi resolvido.
2. Brilho 5/10. Teste visual executou em fb0, 640x480, 32 bpp, stride 2560,
por 90 segundos e terminou com result=0/interrupted=0. Isso confirma execução
do teste, não que o painel exibiu os pixels. Usuário não viu o padrão.
3. DSI card1 selecionado com modo 640x480. panel-id=1 é configuração do DT,
não identificação automática do painel físico. O perfil continua não validado.
4. EmulationStation iniciou depois do teste, mas abortou três vezes (~114,
121 e 128 s), com std::logic_error: basic_string: construction from null
is not valid. Também houve Permission denied ao criar /home/player/.cache.
Não há prova de que o aviso de cache cause o aborto. O log es_log.txt não
foi encontrado no caminho /home/player/.emulationstation/es_log.txt.
5. Power curto registrado em ~413,65 s. poweroff.target alcançado e Syncing
filesystems and block devices registrado em ~415,75 s: desligamento normal.

Conclusão e próxima etapa:
Há dois problemas a investigar separadamente: ausência de imagem mesmo no
teste anterior ao menu; e aborto do EmulationStation. Investigar permissões
do diretório do usuário e origem da string nula em cópia/build local. Depois,
preparar comparação controlada panel1/panel2 mantendo restante da imagem igual.
Não concluir defeito físico nem prometer que trocar o perfil resolverá.
Nenhuma nova imagem foi gerada nesta etapa e o cartão não foi alterado.

Comandos executados: inventário Get-Disk/Get-Partition/Get-Volume; cópia do
diagnóstico exportado; Start-Process -Verb RunAs do leitor PowerShell;
wsl -d Ubuntu -u root -- bash work/extract-third-boot.sh (caminho absoluto
em /mnt/c usado); debugfs rdump/cat sem -w; qemu-arm-static com journalctl
ARM --directory sobre journals extraídos; consultas locais Get-Content/rg.
Scripts exatos preservados na pasta de evidências. Imagem bruta, journals
integrais e credenciais privadas não são incluídos no Git.
''',encoding='utf-8')
print('Diagnóstico e evidências gravados no repositório.')
