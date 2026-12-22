from luft import *
import importlib, argparse
parts=[
    ('rain','rain','Mist-and-rain'),
    ('rain','water','Tussock-and-steamer'),
    ('rain','railway','Railway'),
    ('street','paving','Paving'),
    ('street','works','Factory-and-wharf'),
    ('street','omens','Gas-linen-and-wings'),
    ('street','bells','Bell-towers'),
    ('score','keys','Fortepiano'),
    ('score','bow','Chamber-strings'),
    ('score','reed','Harmonium-and-brass'),
    ('places','home','Interior-and-linen'),
    ('places','trade','Station-and-ferry')]
def cache(i):
    return P/'cache'/('v%02d.npy'%i)
def make(i):
    path=cache(i)
    path.parent.mkdir(exist_ok=True)
    module,fn,tag=parts[i-1]
    start=time.monotonic()
    engine=importlib.import_module(module)
    seed(100*i)
    y=getattr(engine,fn)(stereo())
    assert y.shape==(N,2) and y.dtype==np.float32 and np.isfinite(y).all(),y.dtype
    print(tag,round(db(rms(y)),2),round(db(abs(y).max()),1),'dBFS',round(time.monotonic()-start,1),'s',flush=True)
    np.save(path,y)
if __name__=='__main__':
    for i in sys.argv[1:]:make(int(i))

