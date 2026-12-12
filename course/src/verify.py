"""Check every decoded picture, sentence start, subtitle interval, chapter and the audio stream."""
import av, re, json, math,hashlib
import numpy as np
from PIL import Image
from assemble import ROOT,MEDIA,TMP,SRC_CH,tim,lesson
def verify():
    m=MEDIA/'SRAM.mp4'
    desc=json.loads((MEDIA/'index.json').read_text(encoding='utf8'))
    expected=desc['duration'];cues=desc['cues'];chap=desc['chapters']
    count=0
    for ch in SRC_CH:
        pack=json.loads((TMP/f'{ch:02}.json').read_text(encoding='utf8'))
        count+=pack['frames']
    with av.open(str(m)) as v:
        vs=v.streams.video[0];as_=v.streams.audio[0]
        times=(float(vs.time_base*vs.duration),float(as_.time_base*as_.duration))
        print('streams',times,expected,vs.codec_context.width,vs.codec_context.height,vs.codec_context.name,as_.codec_context.name,flush=True)
        assert (vs.codec_context.width,vs.codec_context.height)==(1920,1080)
        assert max(abs(z-expected) for z in times)<.05
        raw=v.chapters() if callable(v.chapters) else v.chapters
        assert len(raw)==16
        for a,b in zip(raw,chap):
            assert abs(float(a['start']*a['time_base'])-b['t'])<.01 and b['title'] in a['metadata']['title']
        print('Chapter metadata OK',flush=True)
        vs.codec_context.thread_count=3
        pts=[];total=0;energy=0;peak=0
        for packet in v.demux(vs,as_):
            for frame in packet.decode():
                if isinstance(frame,av.VideoFrame):pts.append(float(frame.pts*frame.time_base))
                else:
                    samples=frame.to_ndarray()
                    energy+=float((samples*samples).sum())
                    total+=samples.size
                    peak=max(peak,float(np.max(np.abs(samples))))
        print('frames',len(pts),count,'samples',total, 'peak',peak,'RMS dB',10*math.log10(energy/total),flush=True)
        assert len(pts)==count and np.all(np.diff(pts)>0)
        assert abs(total/44100-expected)<.05 and peak>.2 and energy/total>.0001
    err=max(min(abs(np.array(pts)-x[0])) for x in cues)
    print('max timing error for sentence starts',err)
    assert err<.005
    def ts(x):
        h,m,s,j=map(int,re.split('[:,]',x))
        return 3600*h+60*m+s+j/1000
    for code,indices in [('zh',[3]),('en',[4]),('zh-en',[3,4])]:
        sub=(MEDIA/f'SRAM.{code}.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
        assert len(sub)==705
        prior=0
        for i,(a,b) in enumerate(zip(sub,cues)):
            n,t,*txt=a.splitlines()
            start,end=map(ts,t.split(' --> '))
            assert int(n)==i+1 and prior<=start<end<=expected and abs(b[0]-start)<.001 and txt==[b[j] for j in indices]
            prior=end
    # Compare read measurements against every run of the laboratory testbench.
    for cap,want in zip([25,50,100],[36,65,122]):
        t,wl,bl,br,q,qb,pre,wr=np.loadtxt(ROOT/'lab'/f'cell_{cap}f.csv',delimiter=',',skiprows=1).T
        assert np.where(wl>=.5)[0][0]==820 and np.where((br-bl)>.1)[0][0]-820==want
        assert q[2000]<.1 and q[3600]>.9 and q[5000]>.9 and qb[5000]<.1
    rep=dict(sha256=hashlib.sha256(m.read_bytes()).hexdigest(),size_bytes=m.stat().st_size,video_seconds=times[0],audio_seconds=times[1],
        decoded_frames=count,chapter_marks=len(raw),scenes=sum(len(x['sections']) for x in chap),bilingual_cues=len(cues),
        max_video_cue_error_s=err,audio_peak=peak,audio_rms_dbfs=10*math.log10(energy/total),spice_read_delta_100mV_ps=[36,65,122])
    (ROOT/'verification.json').write_text(json.dumps(rep,indent=2),encoding='utf8')
    print(rep)
if __name__=='__main__':verify()
