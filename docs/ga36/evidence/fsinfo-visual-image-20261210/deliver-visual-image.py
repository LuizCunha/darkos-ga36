import hashlib,json,pathlib,shutil
base=pathlib.Path('/home/lcunha/ga36-build/fsinfo-visual-image-20261210')
build=pathlib.Path(next(x.split('=',1)[1] for x in (base/'image-build.log').read_text().splitlines() if x.startswith('BUILD_DIRECTORY=')))
validation=json.loads((build/'correction-validation.json').read_text())
assert validation['status']=='PASS-offline' and validation['visual_test_enabled'] is True
assert json.loads((build/'image-validation.json').read_text())['status']=='file-level-validation-passed-not-hardware-boot-tested'
manifest=json.loads((build/'image-manifest.json').read_text())
variant=next(v for v in manifest['variants'] if v['panel']==1)
dest=pathlib.Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/ga36-lab/images/fsinfo-visual-20261210')
dest.mkdir(parents=True,exist_ok=False)
name='darkos-ga36-panel1-teste-visual-20261210.img'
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
         'profile':'panel1','status':'validated-local-file-ready-for-rufus',
         'physical_card_written':False,'hardware_boot_test':'pending'}
(base/'delivery.json').write_text(json.dumps(receipt,indent=2)+'\n')
(dest/'LEIA-ME.txt').write_text('''Imagem de diagnostico visual dArkOS-GA36 — 10/12/2026.
Use darkos-ga36-panel1-teste-visual-20261210.img no Rufus.
O padrao de cores aparece por 90 segundos em cada boot, antes do menu.\nObserve desde a ligacao: borda branca, vermelho/verde/azul e quadriculado.\nO arquivo tem 4 GiB; a partição de jogos será expandida no primeiro boot.
Perfil panel1 mantido para comparar com o teste anterior.
Correções: expansão FAT32 de 64 GB, ausência de marcadores Docker,
seleção do display DSI e brilho inicial sem substituir preferência salva.
Imagem validada em arquivo; o novo boot no console ainda não foi testado.
Gravar substitui o conteúdo do cartão selecionado. Confira o dispositivo.
Não formatar pelo Windows a partição Linux que ele não reconhece.
Credenciais de recuperação anteriores preservadas; imagem privada/local.
''')
print(json.dumps(receipt,indent=2),flush=True)
