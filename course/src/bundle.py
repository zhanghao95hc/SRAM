"""Create a portable offline course bundle without caches, fonts or TTS weights."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
from hashlib import sha256
import json
root=Path(__file__).resolve().parents[1]
repo=root.parent
files=[root/n for n in ['index.html','README.md','requirements.txt','sources.md','transcript.md','verification.json']]
for d in ('media','src','lab'):
    files.extend(p for p in (root/d).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
files.extend(p for p in (repo/'study').rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix in ('.svg','.png','.md','.json','.csv','.v','.py'))
files.extend([repo/n for n in ['THIRD_PARTY_NOTICES.md','third_party/OpenRAM-LICENSE.txt']])
tech=repo/'OpenRAM/technology/freepdk45'
files.extend([tech/n for n in ['models/APACHE-LICENSE-2.0.txt','models/tran_models/models_nom/NMOS_VTG.inc','models/tran_models/models_nom/PMOS_VTG.inc','sp_lib/cell_1rw.sp']])
zpath=root/'SRAM-course.zip'
with ZipFile(zpath,'w',ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(files):
        dest=p.relative_to(repo).as_posix()
        z.write(p,dest,compress_type=ZIP_STORED if p.suffix in {'.mp4','.png','.jpg'} else ZIP_DEFLATED)
    z.writestr('START-HERE.txt','请先解压整个文件。打开 course/index.html 可按章节、关键词和台词播放。直接观看请打开 course/media/SRAM.mp4。课程说明见 course/README.md。实验依赖在 OpenRAM 文件夹，只有本实验用到的模型与单元，完整源码版本请查阅 course/sources.md。'.encode('utf-8-sig'))
with ZipFile(zpath) as z:
    assert z.testzip() is None
    assert len(z.namelist())==len(set(z.namelist()))
    assert sha256(z.read('course/media/SRAM.mp4')).hexdigest()==json.loads(z.read('course/verification.json'))['sha256']
    for path in ['course/index.html','course/media/cover.jpg','course/media/SRAM.en.srt','course/media/SRAM.zh.srt','course/media/SRAM.zh-en.srt','study/results/timing_events.json','course/src/lessons/16.json']:
        assert path in z.namelist()
    print(len(z.namelist()),'files, bytes',zpath.stat().st_size)
