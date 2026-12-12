"""Assemble the visual chapters without re-encoding, then add one continuous AAC track."""
import json,math,subprocess,sys
import imageio_ffmpeg
from voice import ROOT,TMP,SRC,lesson,clipname
import soundfile as sf
FF=imageio_ffmpeg.get_ffmpeg_exe()
MEDIA=ROOT/'media';MEDIA.mkdir(exist_ok=True)
SRC_CH=range(1,17)
FPS=24
def tim(ticks,srt=False):
    ms=round(ticks*1000/FPS)
    h,m,s=ms//3600000,ms//60000%60,ms//1000%60
    return f'{h:02}:{m:02}:{s:02}'+(f',{ms%1000:03}' if srt else '')
def sub(cues,folder):
    for tag,fields in [('zh',['z']),('en',['e']),('zh-en',['z','e'])]:
        texts=[]
        for i,q in enumerate(cues):
            txt='\n'.join(q[f] for f in fields)
            texts.append(f"{i+1}\n{tim(q['start'],1)} --> {tim(q['off'],1)}\n{txt}\n\n")
        (folder/f'SRAM.{tag}.srt').write_text(''.join(texts).rstrip('\n')+'\n',encoding='utf-8-sig')
def prepare():
    cues=[];clock=0;chapters=[];md=['# SRAM 设计与验证 · 中英对照讲义\n\n时间为完整视频中的位置，包含片头。点击离线目录中的句子可从对应位置播放。','\n第 8 至 10 章的时间 u 是无量纲教学假设。第 11 章的电路数据来自 FreePDK45 单元级仿真。\n']
    refs=['# 课程资料与核查入口\n\n案例固定于 OpenRAM 1.2.50，子模块提交 2f7b3866418ac1ce17ad959207a1489033d8c577。本文件内本地路径均相对于 SRAM 仓库根目录。来源用于讲解和再现，不能作为特定工艺的签核结论。']
    meta=[';FFMETADATA1','title=SRAM 设计与验证 · 从 6T 到交付','comment=Mandarin narration with Chinese and English open captions.']
    videos=['ffconcat version 1.0']
    for i in SRC_CH:
        a=lesson(i)
        pack=json.loads((TMP/f'{i:02}.json').read_text(encoding='utf8'))
        assert pack['title']==a['title']
        head=f"{i:02}  {a['title']}"
        md.append(f"\n## {tim(clock)}   {head}\n\n{a['en']}\n")
        refs.append('\n## '+head+'\n')
        for r in a['sources']:refs.append('- '+r)
        chapters.append(dict(ch=i,t=clock/FPS,title=a['title'],en=a['en'],sections=[]))
        meta+=['[CHAPTER]','TIMEBASE=1/24',f'START={clock}',f"END={clock+pack['ticks']}",'title='+head]
        videos.append(f"file '{i:02}.mp4'")
        for c in pack['cues']:
            scene=a['scenes'][c['idx']-1]
            assert scene['lines'][c['k']]==[c['z'],c['e']]
            au=sf.info(clipname(c['z']))
            assert c['off']-c['start']-3==math.ceil((au.frames+1)*FPS/au.samplerate),('Changed narration',i,c['z'])
            for f in ['start','off','end']:c[f]+=clock
            if c['k']==0:
                chapters[-1]['sections'].append([c['start']/FPS,scene['title'],scene['formula']])
                md.append(f"\n### {tim(c['start'])}   {i:02}.{c['idx']:02}   {c['title']}\n\n**{scene['formula']}**\n")
            md.append(f"\n**{tim(c['start'])}** {c['z']}<br>\n{c['e']}\n")
            cues.append(c)
        clock+=pack['ticks']
    assert len(cues)==705 and all(q['off']<=r['start'] for q,r in zip(cues,cues[1:]))
    sub(cues,MEDIA)
    (ROOT/'transcript.md').write_text('\n'.join(md),encoding='utf-8')
    (ROOT/'sources.md').write_text('\n'.join(refs),encoding='utf-8')
    (TMP/'chapters.ffmeta').write_text('\n'.join(meta)+'\n',encoding='utf-8')
    (TMP/'video.txt').write_text('\n'.join(videos)+'\n',encoding='utf-8')
    obj=dict(chapters=chapters,duration=clock/FPS,cues=[[q['start']/FPS,q['ch'],q['idx'],q['z'],q['e']] for q in cues])
    json_data=json.dumps(obj,ensure_ascii=False,separators=(',',':'))
    (MEDIA/'index.json').write_text(json_data,encoding='utf-8')
    if (SRC/'player.html').exists():
        (ROOT/'index.html').write_text((SRC/'player.html').read_text(encoding='utf-8').replace('COURSE_DATA_HERE',json_data.replace('</','<\\/')),encoding='utf-8')
    print('Duration',tim(clock),'chapters',len(chapters),'sections',sum(len(c['sections']) for c in chapters),'lines',len(cues))
    for c in chapters:print(tim(round(c['t']*FPS)),c['title'])
    return clock
def mux(clock):
    with sf.SoundFile(TMP/'voice.wav','w',samplerate=44100,channels=1,subtype='PCM_16') as out:
        for ch in SRC_CH:
            d,sr=sf.read(TMP/f'{ch:02}.wav',dtype='int16')
            assert sr==44100
            out.write(d)
    assert abs(sf.info(TMP/'voice.wav').duration-clock/FPS)<.001
    args=[FF,'-hide_banner','-v','warning','-y','-f','concat','-safe','0','-i','video.txt','-i','voice.wav','-f','ffmetadata','-i','chapters.ffmeta',
        '-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','112k','-metadata:s:a:0','language=zho',
        '-metadata:s:v:0','title=SRAM | 中文 + English','-movie_timescale','12000','-video_track_timescale','24000','-movflags','+faststart',str(MEDIA/'SRAM.mp4')]
    with (TMP/'mux.log').open('w') as log:
        subprocess.run(args,cwd=TMP,check=True,stderr=log)
    print('MP4 bytes',(MEDIA/'SRAM.mp4').stat().st_size)
if __name__=='__main__':
    d=prepare()
    if 'text-only' not in sys.argv:mux(d)
