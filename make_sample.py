import subprocess, math, random, wave, os, urllib.request, urllib.parse, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
W,H,FPS,DUR=1280,720,24,60
TEXT=("Let me tell you a story. In a small village, a young boy named Arham found an old lamp beside the road. "
"Everyone laughed and said, it is broken, throw it away. "
"But Arham cleaned it, repaired its handle, and lit it every evening for travelers crossing the dark bridge. "
"One stormy night, the whole village lost its light, and fear spread from house to house. "
"Then, from the bridge, Arham's little lamp began to glow. "
"One by one, people followed its flame, shared their candles, and helped one another home. "
"By morning, the village was safe. The elder smiled and said, a good heart never waits to become great before doing good. "
"Remember, even a small light, carried with kindness, can guide an entire world out of darkness.")
subprocess.run(['edge-tts','--voice','en-US-ChristopherNeural','--rate=-8%','--pitch=-4Hz','--text',TEXT,'--write-media','voice_raw.mp3'],check=True)
dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0','voice_raw.mp3']))
tempo=max(0.85,min(1.18,dur/55.0)); print('raw voice',dur,'tempo',tempo)
subprocess.run(['ffmpeg','-y','-i','voice_raw.mp3','-filter:a',f'atempo={tempo}','-ar','16000','-ac','1','voice.wav'],check=True)
sr=16000; t=np.arange(sr*DUR)/sr; pad=np.zeros_like(t)
chords=[(110,164.81,261.63),(87.31,130.81,220),(98,146.83,246.94),(130.81,196,329.63)]
for i,ch in enumerate(chords*4):
    a=i*3.75; m=(t>=a)&(t<a+4.2); env=np.minimum(1,np.minimum((t[m]-a)/1.2,(a+4.2-t[m])/1.2))
    for f in ch: pad[m]+=0.035*env*(np.sin(2*np.pi*f*t[m])+0.35*np.sin(4*np.pi*f*t[m]))
pad*=np.minimum(1,np.minimum(t/2,(DUR-t)/3))
with wave.open('pad.wav','wb') as wf:
    wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((pad*32767).astype('<i2').tobytes())
with wave.open('voice.wav') as wf:
    raw=np.frombuffer(wf.readframes(wf.getnframes()),dtype='<i2').astype(float)/32768
voice_dur=len(raw)/sr; offset=2.0; rms=[]
for i in range(DUR*FPS):
    c=int((i/FPS-offset)*sr); seg=raw[max(0,c-500):c+500] if c>=0 else np.array([])
    rms.append(float(np.sqrt(np.mean(seg**2))) if len(seg) else 0)
rms=np.convolve(np.array(rms),np.ones(3)/3,mode='same')
scale=np.percentile(rms[rms>0.01],92) if np.any(rms>0.01) else 1
open_amt=np.clip((rms/scale-0.08)*1.25,0,1)
bg=None
try:
    prompt=urllib.parse.quote('cinematic movie still, small village bridge at night, one warm glowing lamp, storm clouds clearing, houses with candle light, teal and orange, no people, wide shot')
    urllib.request.urlretrieve(f'https://image.pollinations.ai/prompt/{prompt}?width=1280&height=720&seed=42&nologo=true','bg.jpg')
    bg=Image.open('bg.jpg').convert('RGB').resize((W,H))
    bg=ImageEnhance.Brightness(bg.filter(ImageFilter.GaussianBlur(1.5))).enhance(0.72); print('AI background ok')
except Exception as e:
    print('background fallback',e); bg=Image.new('RGB',(W,H)); d=ImageDraw.Draw(bg)
    for y in range(H):
        k=y/H; d.line([(0,y),(W,y)],fill=(int(8+70*(1-k)),int(18+55*(1-k)),int(45+45*(1-k))))
    random.seed(7)
    for x in range(0,W,55):
        bh=random.randint(180,420); d.rectangle([x,H-bh,x+48,H],fill=(8,14,28))
        for _ in range(35): d.point((x+random.randint(4,44),H-bh+random.randint(8,bh-8)),fill=(255,190,90))
vig=Image.new('L',(W,H),0); ImageDraw.Draw(vig).ellipse([-220,-160,W+220,H+160],fill=255); vig=vig.filter(ImageFilter.GaussianBlur(130))
black=Image.new('RGB',(W,H),(0,0,0))
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
title_f=ImageFont.truetype(FB,54); sub_f=ImageFont.truetype(FB,30); small_f=ImageFont.truetype(FR,22)
sentences=[s.strip()+'.' for s in TEXT.split('.') if s.strip()]
weights=np.array([len(s) for s in sentences],float); ends=offset+voice_dur*np.cumsum(weights)/weights.sum(); starts=np.concatenate([[offset],ends[:-1]])
def draw_character(img,cx,cy,s,mouth,blink,brow):
    d=ImageDraw.Draw(img,'RGBA')
    d.polygon([(cx-250*s,720),(cx-205*s,cy+185*s),(cx-95*s,cy+145*s),(cx+95*s,cy+145*s),(cx+205*s,cy+185*s),(cx+250*s,720)],fill=(16,22,38,255))
    d.polygon([(cx-95*s,cy+145*s),(cx,cy+330*s),(cx+95*s,cy+145*s),(cx+42*s,cy+132*s),(cx-42*s,cy+132*s)],fill=(235,232,225,255))
    d.polygon([(cx-95*s,cy+145*s),(cx-18*s,cy+250*s),(cx-55*s,cy+150*s)],fill=(28,38,62,255))
    d.polygon([(cx+95*s,cy+145*s),(cx+18*s,cy+250*s),(cx+55*s,cy+150*s)],fill=(28,38,62,255))
    d.polygon([(cx-16*s,cy+150*s),(cx+16*s,cy+150*s),(cx+10*s,cy+300*s),(cx,cy+330*s),(cx-10*s,cy+300*s)],fill=(128,24,36,255))
    d.rectangle([cx-42*s,cy+92*s,cx+42*s,cy+165*s],fill=(176,116,82,255))
    d.ellipse([cx-112*s,cy-18*s,cx-82*s,cy+48*s],fill=(190,128,90,255)); d.ellipse([cx+82*s,cy-18*s,cx+112*s,cy+48*s],fill=(190,128,90,255))
    d.ellipse([cx-98*s,cy-128*s,cx+98*s,cy+128*s],fill=(205,144,102,255))
    d.pieslice([cx-98*s,cy-128*s,cx+98*s,cy+128*s],start=55,end=125,fill=(182,120,84,120))
    d.ellipse([cx-72*s,cy+28*s,cx-25*s,cy+72*s],fill=(220,160,116,90)); d.ellipse([cx+25*s,cy+28*s,cx+72*s,cy+72*s],fill=(220,160,116,90))
    d.arc([cx-82*s,cy+18*s,cx+82*s,cy+132*s],start=18,end=162,fill=(45,32,28,150),width=max(2,int(13*s)))
    d.pieslice([cx-104*s,cy-145*s,cx+104*s,cy+35*s],start=180,end=360,fill=(28,22,20,255))
    d.polygon([(cx-104*s,cy-55*s),(cx-88*s,cy-132*s),(cx-20*s,cy-108*s),(cx+45*s,cy-138*s),(cx+104*s,cy-70*s),(cx+92*s,cy-28*s),(cx+55*s,cy-82*s),(cx-15*s,cy-70*s),(cx-72*s,cy-88*s),(cx-94*s,cy-25*s)],fill=(34,27,24,255))
    by=cy-38*s-brow*7*s
    d.line([(cx-62*s,by),(cx-22*s,by-5*s)],fill=(30,22,18,255),width=max(2,int(8*s)))
    d.line([(cx+22*s,by-5*s),(cx+62*s,by)],fill=(30,22,18,255),width=max(2,int(8*s)))
    for ex in (-42,42):
        if blink: d.line([(cx+(ex-19)*s,cy-14*s),(cx+(ex+19)*s,cy-14*s)],fill=(35,25,20,255),width=max(2,int(5*s)))
        else:
            d.ellipse([cx+(ex-20)*s,cy-25*s,cx+(ex+20)*s,cy-3*s],fill=(245,242,235,255))
            d.ellipse([cx+(ex-9)*s,cy-23*s,cx+(ex+9)*s,cy-5*s],fill=(62,38,24,255))
            d.ellipse([cx+(ex-4)*s,cy-19*s,cx+(ex+4)*s,cy-11*s],fill=(5,5,5,255))
            d.ellipse([cx+(ex+2)*s,cy-21*s,cx+(ex+6)*s,cy-17*s],fill=(255,255,255,255))
    d.line([(cx+3*s,cy-8*s),(cx-5*s,cy+38*s),(cx+12*s,cy+43*s)],fill=(150,92,62,255),width=max(2,int(5*s)))
    mw=(34+10*mouth)*s; mh=(3+27*mouth)*s; my=cy+78*s
    d.ellipse([cx-mw,my-mh,cx+mw,my+mh],fill=(72,18,22,255),outline=(132,58,52,255),width=max(2,int(5*s)))
    if mouth>0.18:
        d.rectangle([cx-mw*0.72,my-mh,cx+mw*0.72,my-mh+9*s],fill=(242,238,228,255))
        d.ellipse([cx-mw*0.45,my+mh*0.25,cx+mw*0.45,my+mh],fill=(165,72,78,255))
    d.arc([cx-mw,my-8*s,cx+mw,my+10*s],start=200,end=340,fill=(170,82,72,255),width=max(2,int(4*s)))
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','voice.wav','-i','pad.wav','-filter_complex','[1:a]adelay=2000|2000,volume=1.0[v];[2:a]volume=0.55[p];[v][p]amix=inputs=2:duration=first:dropout_transition=0[a]','-map','0:v','-map','[a]','-t','60','-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','medium','-c:a','aac','-b:a','160k','-movflags','+faststart','hybrid-sample-1min.mp4'],stdin=subprocess.PIPE)
random.seed(11); particles=[(random.random()*W,random.random()*H,random.uniform(25,90)) for _ in range(90)]
for i in range(DUR*FPS):
    tt=i/FPS; zoom=1+0.07*tt/DUR; cw,ch=int(W/zoom),int(H/zoom); x0=(W-cw)//2+int(14*math.sin(tt*0.18)); y0=(H-ch)//2
    frame=bg.crop((x0,y0,x0+cw,y0+ch)).resize((W,H))
    frame=Image.composite(frame,black,vig.point(lambda p:int(p*0.88+30)))
    d=ImageDraw.Draw(frame,'RGBA')
    for px,py,sp in particles:
        yy=(py+tt*sp)%H; xx=(px+18*math.sin(tt+py))%W; d.ellipse([xx,yy,xx+3,yy+3],fill=(255,205,140,90))
    m=float(open_amt[i]); bob=math.sin(tt*1.7)*3+m*4; cx=W//2+math.sin(tt*0.55)*10; cy=300+bob; s=1.02+0.05*tt/DUR
    d.ellipse([cx-190*s,cy-190*s,cx+190*s,cy+230*s],fill=(255,170,80,28))
    draw_character(frame,cx,cy,s,m,blink=(tt%3.9)<0.11,brow=m)
    d=ImageDraw.Draw(frame,'RGBA')
    d.rectangle([0,0,W,54],fill=(0,0,0,255)); d.rectangle([0,H-54,W,H],fill=(0,0,0,255))
    if tt<4.2:
        a=int(255*min(1,tt/0.8,(4.2-tt)/0.8)); d.text((W//2,82),'THE LITTLE LAMP',font=title_f,anchor='ma',fill=(255,226,170,a))
        d.text((W//2,142),'A one-minute moral story',font=small_f,anchor='ma',fill=(255,255,255,a))
    for si,sent in enumerate(sentences):
        if starts[si]<=tt<ends[si]:
            lines=textwrap.wrap(sent,58); boxh=24+len(lines)*38
            d.rounded_rectangle([190,H-72-boxh,W-190,H-66],radius=14,fill=(0,0,0,165))
            for li,line in enumerate(lines): d.text((W//2,H-62-boxh+li*38),line,font=sub_f,anchor='ma',fill=(255,244,214,255))
    if tt>57.5: d.text((W//2,590),'Moral: Small kindness can light the way for everyone',font=small_f,anchor='ma',fill=(255,255,255,220))
    fade=min(1,tt/0.7,(DUR-tt)/1.0)
    if fade<1: frame=Image.blend(black,frame,max(0,fade))
    proc.stdin.write(frame.tobytes())
proc.stdin.close(); proc.wait(); print('done',os.path.getsize('hybrid-sample-1min.mp4'))
