"""Local sentence-level Mandarin narration. No network calls at render time."""
import hashlib, json, re, time, sys, os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import soundfile as sf
import cn2an

ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'src'
TMP=ROOT/'.build'
WAV=TMP/'clips'
WAV.mkdir(parents=True,exist_ok=True)
MODEL=TMP/'voice'/'vits-melo-tts-zh_en'
SPEED=1.02
def speak(zh):
    # This voice defaults to xing for 行 and zhang for 长. Apply contextual
    # pronunciation hints to speech only. Text captions retain the source words.
    s=re.sub(r"(?<!执)(?<!运)(?<!平)(?<!并)(?<!另)行(?!为)", "航",zh)
    s=s.replace("长","常").replace("重读","重新读").replace("重名","同名").replace("重跑","重新跑").replace("重选","重新选")
    s=s.replace("重定向","虫定向").replace("行译码","航译码")
    s=re.sub("(?<=压)差|(?<=相)差|(?<=作)差|差(?=十个|五个|值)", "插",s)
    for k,v in [
        ('OpenRAM','open ram'),('SRAM','ess ram'),('DRAM','dee ram'),('SPICE','斯派斯'),('Liberty','利伯提'),('SKY130','斯凯一三零'),('FreePDK45','四十五纳米教学工艺'),
        ('6T','六管'),('8T','八管'),('10T','十管'),('1RW','单读写'),('RBL','副本位线'),('SAE','感放使能'),('WEN','写使能'),('WL','字线'),('BL','位线'),('QB','反相节点'),('Q','存储节点'),('PVT','工艺电压温度'),('PEX','寄生提取'),('MOS','莫斯'),('RC','电阻电容'),
        ('ngspice','恩吉斯派斯'),('MBIST','存储器内建自测'),('VDD','供电电压'),('STA','静态时序分析'),
        ('＋','加'),('×','乘以'),('−','减'),('=','等于'),('→','到'),('“',''),('”',''),('：','，'),('；','。'),('、','，'),('？','？')]:
        s=s.replace(k,v)
    s=re.sub(r'(\d+(?:\.\d+)?)%',r'百分之\1',s)
    s=re.sub(r'\d+(?:\.\d+)?',lambda m:cn2an.an2cn(m[0]),s)
    return re.sub(r'\s+',' ',s).strip()
def clipname(zh):
    return WAV/(hashlib.sha256(f'{SPEED}|v1|{speak(zh)}'.encode()).hexdigest()[:24]+'.wav')
def init():
    import sherpa_onnx as so
    global engine
    d=lambda f:str(MODEL/f)
    cfg=so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(
        model=d('model.onnx'),tokens=d('tokens.txt'),lexicon=d('lexicon.txt'),noise_scale=0.49,noise_scale_w=0.54),num_threads=2))
    assert cfg.validate()
    engine=so.OfflineTts(cfg)
def synth(zh):
    dest=clipname(zh)
    if dest.exists(): return sf.info(dest).duration
    audio=engine.generate(speak(zh),sid=0,speed=SPEED)
    rate=audio.sample_rate
    a=np.asarray(audio.samples,dtype='float32')
    assert len(a)>rate and np.max(np.abs(a))>0.05,zh
    a-=np.mean(a)
    idx=np.flatnonzero(abs(a)>0.006)
    a=a[max(0,idx[0]-int(.07*rate)):idx[-1]+int(rate*.13)]
    # Conservative per-sentence gain followed by whole-program loudness check.
    a*=min(.095/np.sqrt(np.mean(a*a)),.94/np.max(abs(a)))
    n=int(.009*rate)
    a[:n]*=np.linspace(0,1,n)
    a[-n:]*=np.linspace(1,0,n)
    tmp=dest.with_suffix('.%s.wav'%os.getpid())
    sf.write(tmp,a,rate)
    tmp.replace(dest)
    return len(a)/rate
def lesson(i):
    return json.loads((SRC/'lessons'/f'{i:02}.json').read_text(encoding='utf-8-sig'))
def jobs(i):return [z for s in lesson(i)['scenes'] for z,e in s['lines']]
if __name__=='__main__':
    if 'test' in sys.argv:
        init()
        for line in jobs(1)[:2]:
            t=time.time()
            print(line,speak(line),synth(line),clipname(line),sf.info(clipname(line)).samplerate,'cost',time.time()-t,flush=True)
    else:
        with ProcessPoolExecutor(int(os.getenv('VOICES','3')),initializer=init) as pool:
            pending=[int(i) for i in sys.argv[1:] if i.isdigit()] or list(range(1,17))
            while pending:
                ready=[i for i in pending if (SRC/'lessons'/f'{i:02}.json').exists()]
                if not ready:
                    if 'watch' in sys.argv:time.sleep(4);continue
                    break
                for i in ready:
                    try:lines=jobs(i)
                    except json.JSONDecodeError:time.sleep(2);continue
                    t=time.time()
                    needed=[z for z in dict.fromkeys(lines) if not clipname(z).exists()]
                    print(i,'sentences',len(lines),'new',len(needed),flush=True)
                    for j,v in enumerate(pool.map(synth,needed)):
                        if j%10==9:print(' ',i,j+1,round(time.time()-t,2),flush=True)
                    sec=sum(sf.info(clipname(z)).duration for z in lines)
                    print('done',i,round(sec,3),'elapsed',round(time.time()-t,2),flush=True)
                    pending.remove(i)
