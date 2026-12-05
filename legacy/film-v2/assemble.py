import json, subprocess, sys
from render import SHOTS, W, H
from PIL import Image, ImageDraw, ImageFont
lines=json.load(open('lines.json'))
F='fonts/Amiri-Bold.ttf'
import os; os.makedirs('subs',exist_ok=True)
for j,(a,b,t) in enumerate(lines):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    fnt=ImageFont.truetype(F,52)
    tw=d.textlength(t,font=fnt,direction='rtl',language='ar')
    pad=40; x0=(W-tw)/2-pad; x1=(W+tw)/2+pad
    d.rounded_rectangle((x0,H-150,x1,H-62),18,fill=(0,0,0,135))
    d.text((W/2,H-106),t,font=fnt,fill=(244,232,205,255),anchor='mm',direction='rtl',language='ar',stroke_width=2,stroke_fill=(0,0,0,255))
    im.save(f'subs/{j:02d}.png')
audio=sys.argv[1]; out=sys.argv[2]
inp=[]; 
for i in range(len(SHOTS)): inp+=['-i',f'clips/{i:02d}.mp4']
fc=''; last='0:v'; acc=0
for i in range(len(SHOTS)-1):
    acc+=SHOTS[i]['S']; tt,d=SHOTS[i]['tr']
    lab=f'x{i}'; fc+=f"[{last}][{i+1}:v]xfade=transition={tt}:duration={d}:offset={acc-d if False else acc}[{lab}];"; last=lab
n=len(SHOTS)
for j,(a,b,t) in enumerate(lines):
    inp+=['-i',f'subs/{j:02d}.png']
    fc+=f"[{last}][{n+j}:v]overlay=0:0:enable='between(t,{a},{b+0.3})'[s{j}];"; last=f's{j}'
inp+=['-i',audio]
fc=fc.rstrip(';')
subprocess.run(['ffmpeg','-y','-loglevel','error',*inp,'-filter_complex',fc,'-map',f'[{last}]','-map',f'{n+len(lines)}:a',
 '-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',out],check=True)
print('done',out)
