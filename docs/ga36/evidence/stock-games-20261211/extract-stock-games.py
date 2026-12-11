from pathlib import Path
import hashlib,json,shutil,subprocess,time
src=Path('/mnt/c/Users/Luiz Henrique/OneDrive/Documentos/imgbkpp.img')
dest=Path('/mnt/c/Users/Luiz Henrique/Desktop/projeto_firmware/ga36-lab/jogos-extraidos-20261211')
dest.mkdir(exist_ok=False)
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for data in iter(lambda:f.read(4*1024*1024),b''):h.update(data)
    return h.hexdigest()
if shutil.disk_usage(dest).free<10*1024**3:raise RuntimeError('Need 10 GiB free for extraction')
before=digest(src)
print('Original SHA256 recorded; extracting read-only source.',flush=True)
groups=[('nes',''),('snes',''),('gb',''),('gba',''),('megadrive',''),('psx',''),('bios',''),('famicom','nes'),('sfc','snes'),('gbc','gb')]
log=dest/'extracao.log';results=[]
for source,parent in groups:
    target=dest/'EASYROMS'/parent;target.mkdir(parents=True,exist_ok=True)
    with log.open('a') as out:
        result=subprocess.run(['mcopy','-s','-m','-i',str(src)+'@@1732268032','::/'+source,str(target)],stdout=out,stderr=out)
    results.append({'source':source,'destination':str(target.relative_to(dest))+'/'+source,'exit':result.returncode})
    (dest/'progresso.json').write_text(json.dumps(results,indent=2)+'\n')
    print(source+': exit='+str(result.returncode),flush=True)
    if result.returncode:raise RuntimeError('Extraction incomplete; consult '+str(log))
files=[]
for p in sorted((dest/'EASYROMS').rglob('*')):
    if p.is_file():files.append({'path':str(p.relative_to(dest/'EASYROMS')),'bytes':p.stat().st_size,'sha256':digest(p)})
after=digest(src)
assert before==after,'Source hash changed unexpectedly'
report={'source':str(src),'source_sha256_before':before,'source_sha256_after':after,'source_unchanged':True,
 'mbr_signature':'c35a','fat_offset':1732268032,'mbr_repaired':False,'physical_card_accessed':False,
 'files':len(files),'bytes':sum(f['bytes'] for f in files),'directories':results}
(dest/'manifesto-arquivos.json').write_text(json.dumps(files,ensure_ascii=False,indent=2)+'\n')
(dest/'resumo.json').write_text(json.dumps(report,indent=2)+'\n')
(dest/'LEIA-ME.txt').write_text('''Jogos extraídos do backup original, sem alterar a imagem nem seu MBR.
Copie o conteúdo da pasta EASYROMS para a partição EASYROMS do cartão.
NES inclui a subpasta famicom; SNES inclui sfc; GB inclui gbc.
PS1 e seus arquivos acompanhantes foram mantidos juntos, inclusive CUE/BIN.
BIOS existentes foram copiadas para bios; não foi feito download de BIOS/jogos.
Arquivos de mídia e listas existentes foram preservados. O funcionamento de
cada jogo/formato e a integridade lógica dos arquivos ainda precisam de teste.
manifesto-arquivos.json registra tamanho e SHA256 de cada arquivo extraído.
Esta cópia não inclui plataformas fora do MVP, como PSP e Dreamcast.
''',encoding='utf-8')
print(json.dumps(report,indent=2),flush=True)
