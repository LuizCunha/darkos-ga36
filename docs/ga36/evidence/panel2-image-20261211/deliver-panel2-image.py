import hashlib,json,pathlib,shutil
base=pathlib.Path('/home/lcunha/ga36-build/es-panel2-image-20261211')
build=pathlib.Path(next(x.split('=',1)[1] for x in (base/'image-build.log').read_text().splitlines() if x.startswith('BUILD_DIRECTORY=')))
validation=json.loads((build/'correction-validation.json').read_text())
assert validation['status']=='PASS-offline' and validation['visual_test_enabled'] is True
assert json.loads((build/'image-validation.json').read_text())['status']=='file-level-validation-passed-not-hardware-boot-tested'
manifest=json.loads((build/'image-manifest.json').read_text())
variant=next(v for v in manifest['variants'] if v['panel']==2)
dest=pathlib.Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/ga36-lab/images/panel2-es-20261211')
dest.mkdir(parents=True,exist_ok=False)
name='darkos-ga36-panel2-menu-corrigido-20261211.img'
temporary=dest/(name+'.partial')
with (build/variant['file']).open('rb') as src, temporary.open('xb') as target:
    shutil.copyfileobj(src,target,4*1024*1024)
assert temporary.stat().st_size==manifest['image_size']
h=hashlib.sha256()
with temporary.open('rb') as f:
    for data in iter(lambda:f.read(4*1024*1024),b''):h.update(data)
assert h.hexdigest()==variant['image_sha256']
temporary.rename(dest/name)
(dest/'SHA256SUMS.txt').write_text(h.hexdigest()+'  '+name+'\n')
for name2 in ['image-manifest.json','image-validation.json','correction-validation.json']:
    shutil.copyfile(build/name2,dest/name2)
shutil.copyfile(base/'build-provenance.json',dest/'build-provenance.json')
receipt={'file':name,'windows_path':str(dest/name).replace('/mnt/c/','C:/'),
         'size_bytes':manifest['image_size'],'sha256':h.hexdigest(),
         'profile':'panel2','status':'validated-local-file-ready-for-rufus',
         'physical_card_written':False,'hardware_boot_test':'pending'}
(base/'delivery.json').write_text(json.dumps(receipt,indent=2)+'\n')
(dest/'LEIA-ME.txt').write_text("""Imagem experimental dArkOS-GA36 — panel2 — 11/12/2026.
Arquivo: darkos-ga36-panel2-menu-corrigido-20261211.img (4 GiB).
Correções: permissões do player, tratamento de falhas do EmulationStation,
Mesa GLES1 habilitado em biblioteca privada, expansão FAT32 validada.
Padrão visual de 90 segundos antes do menu: borda branca, faixas vermelha,
verde e azul, e quadriculado. Observe desde a ligação e aguarde cinco minutos.
Informe se viu padrão, texto ou menu e em qual momento.
Se a tela permanecer preta, tente o toque curto no Power, aguarde o aparelho
desligar e só então retire o cartão para consultar os logs.
Perfil panel2 ainda não validado no aparelho. Testes de software não provam
saída física nem funcionamento da aceleração Lima. Panel1 com o mesmo rootfs
também foi gerado e validado no Ubuntu, para comparação controlada.
O agente não gravou no cartão. Gravar com Rufus substituirá seu conteúdo;
confira o dispositivo selecionado. Não formate a partição Linux pelo Windows.
Imagem privada: credenciais de recuperação preservadas, não publicar.
""",encoding='utf-8')
print(json.dumps(receipt,indent=2),flush=True)
