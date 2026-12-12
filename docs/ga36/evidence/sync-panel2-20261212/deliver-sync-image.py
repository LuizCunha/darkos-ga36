import hashlib,json,pathlib,shutil
base=pathlib.Path('/home/lcunha/ga36-build/sync-image-20261212')
build=pathlib.Path(next(x.split('=',1)[1] for x in (base/'image-build.log').read_text().splitlines() if x.startswith('BUILD_DIRECTORY=')))
validation=json.loads((build/'correction-validation.json').read_text())
assert validation['status']=='PASS-offline' and validation['visual_test_enabled'] is False
assert json.loads((build/'image-validation.json').read_text())['status']=='file-level-validation-passed-not-hardware-boot-tested'
manifest=json.loads((build/'image-manifest.json').read_text())
variant=next(v for v in manifest['variants'] if v['panel']==2)
dest=pathlib.Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/ga36-lab/images/sync-panel2-20261212')
assert validation['sync_marker_enabled'] and validation['mgba_filter_verified']
dest.mkdir(exist_ok=False)
name='darkos-ga36-panel2-sincronia-20261212.img'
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
(dest/'LEIA-ME.txt').write_text("""dArkOS-GA36 panel2 - sincronia - 12/12/2026.
Logs internos do mGBA reduzidos a avisos e erros nos dois modos.
Primeiro teste com TESTE-SINCRONIA.txt presente. GBA e SNES usam audio com VSync desligado.
Jogue a mesma cena por 2 minutos em cada sistema. Saia com FN + Start e desligue pelo menu.
No PC, renomeie TESTE-SINCRONIA.txt para SINCRONIA-OFF.txt e ejete o cartao.
Repita os dois jogos com VSync normal. Compare velocidade, som e cortes horizontais.
Mantenha DESEMPENHO.txt nas duas rodadas. Nao e preciso regravar para comparar.
Mantidos nove sistemas, FN + Start, volume, brilho, bateria e portugues.
DESEMPENHO.txt na particao de jogos ativa a coleta; remover desativa.
Logs ficam na particao Linux: /home/player/.local/state/ga36-performance.
Desligue pelo Power ou menu; recuperacao FAT32 automatica nao foi habilitada.
Backup de jogos e saves antes do Rufus: gravacao substitui o cartao.
Imagem privada; nao publicar. Teste fisico pendente.
""",encoding='utf-8')
print(json.dumps(receipt,indent=2),flush=True)
