"""Selected CC0 acoustic instrument recordings, pinned to the public VSCO CE tree."""
import json, concurrent.futures, urllib.request, urllib.parse, time
from pathlib import Path
base=Path(__file__).resolve().parents[1]
tree=json.loads((base/'checks'/'vsco_tree.json').read_text(encoding='utf8'))
prefix='https://raw.githubusercontent.com/sgossner/VSCO-2-CE/'+tree['sha']+'/'
dest=base/'assets'/'VSCO'
folders=('Brass/F Horn/sus/','Brass/Tenor Trombone/sus/','Strings/Violin Section/','Strings/Viola Section/','Strings/Cello Section/','Strings/Solo Contrabass/SusNV/','Strings/Solo Contrabass/Spic/','Strings/Harp/','Woodwinds/Oboe/Vib/','Woodwinds/Clarinet/susLong/','Woodwinds/Flute/susvib/','Percussion/Timpani/','Percussion/Glock/','Percussion/Susp','Percussion/BassDrum','Percussion/Anvil_Hit1')
def acquire(item):
    name=item['path']
    f=dest/name
    if f.exists() and f.stat().st_size==item['size']:return
    f.parent.mkdir(parents=True,exist_ok=True)
    url=prefix+urllib.parse.quote(name)
    for trial in range(3):
        try:
            with urllib.request.urlopen(url,timeout=32) as stream:raw=stream.read()
            if len(raw)==item['size']:
                f.write_bytes(raw)
                print('ok',name,flush=True)
                return
        except OSError as error:
            print('retry',trial,name,error,flush=True)
            time.sleep(1)
    print('unavailable',name,flush=True)
entries=[x for x in tree['tree'] if x['type']=='blob' and (x['path'] in ['LICENSE','README.md','Readme.txt'] or (x['path'].startswith(folders) and x['path'].lower().endswith('wav')))]
print(len(entries),sum(x['size'] for x in entries)//1000000,'MB',prefix,flush=True)
with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(acquire,entries))
print('DONE',flush=True)
