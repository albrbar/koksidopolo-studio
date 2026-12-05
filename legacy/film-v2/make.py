import subprocess, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os; U=os.environ.get('KS_IMAGES','images/')
F='../fonts/Amiri-Bold.ttf'
W,H=1920,1080
img={'334':U+'caad219d-1000164334.jpg','335':U+'c64646bd-1000164335.jpg','336':U+'15c31867-1000164336.jpg',
 '337':'337crop.png','341':U+'00e1c881-1000164341.png','342':U+'41e2a4f7-1000164342.png',
 '343':U+'4f228e6c-1000164343.png','344':U+'4dbb74d3-1000164344.png'}
RIGHTS='جميع الحقوق محفوظة © مؤسسة قمت – د. رجب البربار'
def font(s): return ImageFont.truetype(F,s)
def txt(d,xy,t,s,fill=(240,228,200),anchor='mm'):
    d.text(xy,t,font=font(s),fill=fill,anchor=anchor,direction='rtl',language='ar',stroke_width=max(1,s//28),stroke_fill=(0,0,0))
def card(lines,name):
    im=Image.new('RGB',(W,H),(8,6,5)); d=ImageDraw.Draw(im)
    y=H/2-(len(lines)-1)*45
    for t,s,c in lines:
        txt(d,(W/2,y),t,s,c); y+=90 if s>50 else 70
    im.save(name)
def plate(key,name,dim=1.0):
    src=Image.open(img[key]).convert('RGB')
    # 2x canvas for smooth zoom
    CW,CH=W*2,H*2
    bg=src.copy(); r=max(CW/bg.width,CH/bg.height)
    bg=bg.resize((int(bg.width*r)+1,int(bg.height*r)+1)).crop((0,0,CW,CH)).filter(ImageFilter.GaussianBlur(40))
    bg=Image.eval(bg,lambda v:int(v*0.35))
    r=min(CW/src.width,CH/src.height); fg=src.resize((int(src.width*r),int(src.height*r)),Image.LANCZOS)
    bg.paste(fg,((CW-fg.width)//2,(CH-fg.height)//2))
    if dim<1: bg=Image.eval(bg,lambda v:int(v*dim))
    d=ImageDraw.Draw(bg)
    d.text((CW-60,60),'تصوّر فني',font=font(44),fill=(230,220,200),anchor='ra',direction='rtl',language='ar',stroke_width=2,stroke_fill=(0,0,0))
    bg.save(name)
def sub(t,name):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rectangle((0,H-190,W,H),fill=(0,0,0,150))
    txt(d,(W/2,H-100),t,54)
    im.save(name)

# timeline: (start,end,kind,key, zoom-direction)
shots=[(0,20,'card','open'),(20,60,'plate','334'),(60,85,'plate','335'),(85,110,'plate','336'),
 (110,155,'plate','337'),(155,190,'plate','341'),(190,230,'plate','342'),(230,260,'plate','343'),
 (260,290,'plate','344'),(290,310,'plate','334d'),(310,332,'card','end')]
subs=[(22,32,'في بحرٍ لا يعرف الهدنة، يولد اسمٌ يخشاه الخصوم قبل أن يروا وجه صاحبه.'),
(33,45,'سمّته سجلات الفرسان «كاتشادياڤولو»... صائد الشيطان. وتناقلته الألسن: «كوكسيدوبولو».'),
(46,58,'وهنا... يتجسّد في فارسٍ عاصر الأخوين عروج وخير الدين بربروس، حتى صار شيطان تاجوراء.'),
(61,72,'سنة 1510... تسقط طرابلس، ويلجأ أهلها ومقاتلوها إلى تاجوراء.'),
(73,84,'وفي البحر، شابٌّ لم يُعرف اسمه بعد... يركب مع عروج، ويبني معه أسطولاً من لا شيء.'),
(86,98,'يُغيرون على مراكب فرسان القديس يوحنا، ويأخذون سفنهم... حتى صارت غنائمهم حكايةً على كل ساحل.'),
(99,108,'هكذا وُلدت الأسطورة... قبل أن تبدأ الحرب.'),
(112,125,'يركب البحر مع عروج... من حصنٍ إلى حصن، ومن نارٍ إلى نار.'),
(126,139,'حتى تلمسان، سنة 1518... حيث يسقط عروج، ولا ينكسر المسار.'),
(140,153,'يحمل خير الدين الراية من بعد أخيه، ويحمل فارسنا معها وصيّة البحر.'),
(157,166,'ونحو سنة 1531... يأتي الأمر من بربروس: إلى تاجوراء.'),
(167,180,'يصير كتخداه، ونائبه الرسمي على ساحلٍ صار جاره الجديد فرسانَ القديس يوحنا،'),
(180,184,'بعد أن سلّمهم الإمبراطور طرابلس سنة 1530.'),
(184,189,'في خلوة القرار والصمت... تُرسم المواجهة.'),
(192,204,'لكن السفن وحدها لا تصنع قاعدة. التفّ حوله أهل تاجوراء،'),
(204,216,'ولحقت به جنزور، وأولاد أبي دبوس، وزواغة، والخمس.'),
(217,229,'ومن هذا الساحل... صار الشاب الذي أغار على سفن الفرسان في البحر جارَهم على البر.'),
(232,242,'سنة 1536... برجٌ قرب طرابلس اسمه برج القائد.'),
(243,250,'في الليل، يزحف الفرسان عليه.'),
(251,259,'يقاتل حتى تُثخنه الجراح... ويسقط البرج.'),
(264,274,'وبعد تلك الليلة، يختفي اسمه من السجلات.'),
(276,288,'لا قبر يُعرف... ولا خبر يُروى.'),
(292,300,'لكن تاجوراء بقيت.'),
(300,309,'وبعد خمسة عشر عاماً، سنة 1551، خرج منها رجالها مع سنان باشا ودرغوت... ودخلوا طرابلس.')]
os.makedirs('seg',exist_ok=True)
G=(214,180,110); C=(240,228,200); S=(170,160,140)
card([('دراما تاريخية مستوحاة من أحداث حقيقية',64,G),('هذه الشخصية مستوحاة من قائد تاجوراء الذي ذكرته المصادر (1531–1536)،',44,C),('وما عدا ذلك تصوّر فني.',44,C)],'open.png')
card([('كوكسيدوبولو: شيطان تاجوراء',88,G),('دراما تاريخية مستوحاة من أحداث حقيقية',46,C),('إنتاج مؤسسة قُمّت الثقافية الاجتماعية',46,C),('اللوحات تصوّر فني ولا تمثّل ملامح شخصيات حقيقية.',36,S),(RIGHTS,36,S)],'end.png')
segs=[]
for i,(a,b,kind,key) in enumerate(shots):
    dur=b-a; fr=dur*25; out=f'seg/{i:02d}.mp4'
    if kind=='card':
        vf=f"scale={W}:{H},fade=in:0:25,fade=out:st={dur-1}:d=1"
        cmd=['ffmpeg','-y','-loglevel','error','-loop','1','-t',str(dur),'-i',f'{key}.png','-vf',vf,'-r','25','-c:v','libx264','-pix_fmt','yuv420p','-preset','fast',out]
    else:
        k=key.rstrip('d'); pn=f'p{key}.png'; plate(k,pn,0.55 if key.endswith('d') else 1.0)
        z_in = i%2==0
        z = f"min(1+0.10*on/{fr},1.10)" if z_in else f"max(1.10-0.10*on/{fr},1.0)"
        vf=(f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s={W}x{H}:fps=25,"
            f"fade=in:0:20,fade=out:st={dur-0.8}:d=0.8")
        cmd=['ffmpeg','-y','-loglevel','error','-i',pn,'-vf',vf,'-frames:v',str(fr),'-c:v','libx264','-pix_fmt','yuv420p','-preset','fast',out]
    subprocess.run(cmd,check=True); segs.append(out); print('seg',i,flush=True)
open('list.txt','w').write(''.join(f"file '{s}'\n" for s in segs))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i','list.txt','-c','copy','base.mp4'],check=True)
# subtitles overlay
inputs=['-i','base.mp4']; chain=''; last='0:v'
for j,(a,b,t) in enumerate(subs):
    sub(t,f'seg/s{j:02d}.png'); inputs+=['-i',f'seg/s{j:02d}.png']
    chain+=f"[{last}][{j+1}:v]overlay=0:0:enable='between(t,{a},{b})'[v{j}];"; last=f'v{j}'
chain=chain.rstrip(';')
total=shots[-1][1]
# ambient sea-like drone
amb=f"anoisesrc=color=brown:amplitude=0.25:duration={total},lowpass=f=400,volume=0.6,afade=in:d=3,afade=out:st={total-4}:d=4"
subprocess.run(['ffmpeg','-y','-loglevel','error',*inputs,'-f','lavfi','-i',amb,'-filter_complex',chain,'-map',f'[{last}]','-map',f'{len(subs)+1}:a',
 '-c:v','libx264','-crf','20','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart','final.mp4'],check=True)
# SRT
def ts(s): return f"{int(s//3600):02d}:{int(s%3600//60):02d}:{int(s%60):02d},000"
open('narration.srt','w').write('\n'.join(f"{k+1}\n{ts(a)} --> {ts(b)}\n{t}\n" for k,(a,b,t) in enumerate(subs)))
print('done')
