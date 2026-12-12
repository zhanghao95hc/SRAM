"""Chapter encoder. Variable-duration frames on a 24 Hz clock with exact PCM alignment."""
import sys,math,time,json,os
from fractions import Fraction
from pathlib import Path
import numpy as np
import av,soundfile as sf
from voice import TMP,ROOT,jobs,clipname,lesson
from master import layout,master,bumper,issues
FPS=24
SR=44100
TB=Fraction(1,FPS)
def sample(tick):return round(tick*SR/FPS)
def timeline(ch):
    base=TMP/f'{ch:02}'
    wav=base.with_suffix('.wav')
    a=lesson(ch)
    trace=[];tick=72
    with sf.SoundFile(wav,'w',samplerate=SR,channels=1,subtype='PCM_16') as w:
        def pad(end):w.write(np.zeros(sample(end)-w.tell(),dtype='float32'))
        pad(tick)
        for j,scene in enumerate(a['scenes'],1):
            for k,(z,e) in enumerate(scene['lines']):
                d,r=sf.read(clipname(z),dtype='int16')
                assert r==SR and 1.3<len(d)/r<21,(z,r,len(d))
                dur=math.ceil((len(d)+1)*FPS/SR)
                end=tick+dur+(22 if k+1==len(scene['lines']) else 10)
                trace.append(dict(ch=ch,idx=j,k=k,z=z,e=e,title=scene['title'],start=tick,off=tick+dur+3,end=end))
                w.write(d);pad(end);tick=end
    return trace,tick
def render(ch):
    a=lesson(ch);trace,total=timeline(ch);t=time.time()
    name=TMP/f'{ch:02}.mp4'
    out=av.open(str(name.with_suffix('.tmp.mp4')),'w')
    v=out.add_stream('libx264',rate=FPS)
    v.codec_context.width,v.codec_context.height=1920,1080
    v.time_base=v.codec_context.time_base=TB
    v.codec_context.pix_fmt='yuv420p'
    v.codec_context.thread_count=4
    v.codec_context.options={'preset':'veryfast','crf':'15','bf':'0','g':'40','tune':'stillimage','x264-params':'scenecut=0:force-cfr=0'}
    dur={};count=0
    def mux(packet):
        packet.duration=dur.pop(packet.pts)
        out.mux(packet)
    def put(im,pts,end,key=False):
        nonlocal count
        f=av.VideoFrame.from_image(im)
        f.pts=pts;f.time_base=TB;dur[pts]=f.duration=end-pts
        if key:f.pict_type=av.video.frame.PictureType.I
        for packet in v.encode(f):mux(packet)
        count+=1
    for i in range(13):put(bumper(ch,a,i/12),i*2,(i+1)*2 if i<12 else 72,i==0)
    for cue in trace:
        j=cue['idx'];k=cue['k']
        s=a['scenes'][j-1];s.update(ch=ch,idx=j)
        start,end=cue['start'],cue['end'];n=len(s['lines'])
        # Give movement to cursors and travelling signals. Use hold frames during explanations.
        moves=s['kind'] in ('plot','lab','labwrite','labread','flow','mux','rbl','floor','march','diff','ctrl','wave','power','array','banks')
        num=max(3,round((end-start)/12)) if moves else 3
        ts=[round(start+(end-start)*i/num) for i in range(num+1)]
        for i,(u,w) in enumerate(zip(ts,ts[1:])):
            p=(k+(i+.5)/num)/n
            put(master(a,s,k,p),u,w,key=k==0 and i==0)
    for packet in v.encode(None):mux(packet)
    out.close()
    assert not dur
    with av.open(str(name.with_suffix('.tmp.mp4'))) as c:
        v=c.streams.video[0]
        assert abs(v.duration*v.time_base-total*TB)<.002,(v.duration*v.time_base,total*TB)
    name.with_suffix('.tmp.mp4').replace(name)
    name.with_suffix('.json').write_text(json.dumps(dict(title=a['title'],en=a['en'],ticks=total,cues=trace,frames=count),ensure_ascii=False),encoding='utf8')
    print(f'DONE {ch:02} {count} frames {total/FPS:.2f}s, rendered in {time.time()-t:.1f}s. Boundary flags:',issues,flush=True)
if __name__=='__main__':
    seq=[int(x) for x in sys.argv[1:] if x.isdigit()] or list(range(1,17))
    wait=time.time()
    while seq:
        for ch in list(seq):
            if 'resume' in sys.argv and (TMP/f'{ch:02}.json').exists():seq.remove(ch);continue
            if any(not clipname(z).exists() for z in jobs(ch)):continue
            print('start',ch,flush=True)
            render(ch)
            seq.remove(ch)
        if seq:
            if time.time()-wait>3600:raise RuntimeError(f'Missing clips: {seq}')
            time.sleep(3)
