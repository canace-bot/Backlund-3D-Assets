"""Acquire the CC0 location recordings used for the feature, from their public HQ previews."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import urlopen
import re,json,html,sys
out=Path(__file__).resolve().parents[1]/'assets'/'field'

def fetch(pair):
    user,num=pair.split('/')
    dst=out/(num+'.mp3')
    if dst.exists():return
    url=f'https://freesound.org/people/{user}/sounds/{num}/'
    page=urlopen(url,timeout=86).read().decode()
    assert 'creativecommons.org/publicdomain/zero/1.0/' in page
    title=html.unescape(re.search('<title>(.*?)</title>',page,re.S)[1]).strip()
    link=re.search(r'https://cdn.freesound.org/previews/\d+/'+num+r'_\d+-hq.mp3',page)[0]
    buf=urlopen(link,timeout=132).read()
    credit={'url':url,'preview':link,'title':title,'author':user,'license':'https://creativecommons.org/publicdomain/zero/1.0/'}
    dst.with_suffix('.json').write_text(json.dumps(credit,ensure_ascii=False,indent=1),encoding='utf8')
    dst.write_bytes(buf)
    print(title,len(buf),flush=True)

with ThreadPoolExecutor(3) as workers:list(workers.map(fetch,sys.argv[1:]))
