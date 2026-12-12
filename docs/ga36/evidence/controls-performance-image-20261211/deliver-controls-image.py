import hashlib,json,pathlib,shutil
base=pathlib.Path('/home/lcunha/ga36-build/controls-performance-image-20261211')
build=pathlib.Path(next(x.split('=',1)[1] for x in (base/'image-build.log').read_text().splitlines() if x.startswith('BUILD_DIRECTORY=')))
validation=json.loads((build/'correction-validation.json').read_text())
assert validation['status']=='PASS-offline' and validation['visual_test_enabled'] is False
assert json.loads((build/'image-validation.json').read_text())['status']=='file-level-validation-passed-not-hardware-boot-tested'
manifest=json.loads((build/'image-manifest.json').read_text())
variant=next(v for v in manifest['variants'] if v['panel']==2)
dest=pathlib.Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/ga36-lab/images/controls-performance-panel2-20261211')
assert dest.is_dir(), "Compressed Windows destination must be prepared first"
name='darkos-ga36-panel2-controles-desempenho-20261211.img'
temporary=dest/(name+'.partial')
# Copy prepared by copy-controls-sparse.ps1; validate bytes before publication.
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
(dest/'LEIA-ME.txt').write_text("""dArkOS-GA36 panel2 - controles e desempenho - 11/12/2026.
Correcao da persistencia dos controles e coleta de desempenho ativa.
Mantidos nove sistemas, FN + Start, volume, brilho, bateria e portugues.
DESEMPENHO.txt na particao de jogos ativa a coleta; remover desativa.
Logs ficam na particao Linux: /home/player/.local/state/ga36-performance.
Desligue pelo Power ou menu; recuperacao FAT32 automatica nao foi habilitada.
Backup de jogos e saves antes do Rufus: gravacao substitui o cartao.
Imagem privada; nao publicar. Teste fisico pendente.
""",encoding='utf-8')
print(json.dumps(receipt,indent=2),flush=True)
