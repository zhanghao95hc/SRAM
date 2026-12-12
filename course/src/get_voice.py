"""Download the pinned public speech model for local rebuilds. Not needed for playback."""
from pathlib import Path
from hashlib import sha256
import tarfile, subprocess, os
from voice import MODEL,TMP
a=TMP/'melo.tar.bz2'
url='https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-melo-tts-zh_en.tar.bz2'
want='e58351ed7149f290a54534538badd4077cdbe6fddc964b24d0bee870415d1514'
if not a.exists():
    subprocess.run(['curl.exe' if os.name=='nt' else 'curl','--fail','--location','--retry','3','-o',str(a),url],check=True)
if sha256(a.read_bytes()).hexdigest()!=want:raise ValueError('Unexpected archive SHA256, check the pinned release.')
MODEL.parent.mkdir(parents=True,exist_ok=True)
with tarfile.open(a) as t:t.extractall(MODEL.parent,filter='data')
print(MODEL)
