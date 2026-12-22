"""Make an independent copy of the offline edit with its full-resolution media."""
from timeline import home,frames,joins
from assemble import delivery,master
from shutil import copy2

edit=delivery/'剪辑工程'
files=['Backlund_Edit.blend','SHOT_LIST.md','素材来源.md']
files += [f'post/{k}.mov' for k in [*frames,'O_clean']]
files += [f'post/joins/{k}.mov' for k in joins]
files += [f'audio/{s}.wav' for s in ('Violin','Continuity','Film')]
files += [f'edit/{s}' for s in ('cuts.csv','joins.csv','sound.csv','bridges.csv','配乐剪辑.md','Backlund.edl','Conform.edl')]
files += [f'edit/Type/T_{f:04}.png' for f in range(80,174)]

for name in files:
    dst=edit/name
    dst.parent.mkdir(exist_ok=True,parents=True)
    copy2(home/name,dst)
copy2(home/'素材来源.md',delivery)
copy2(home/'发布署名.txt',delivery)
copy2(home/'观看与剪辑.md',delivery)
copy2(master,delivery/'贝克兰德_4K_ProRes422HQ.mov')
copy2(home/'audio/FXOnly.wav',delivery/'贝克兰德_仅音效.wav')
copy2(home/'audio/Film.wav',delivery/'贝克兰德_立体声混音.wav')
print(edit,len(files),'project files')
