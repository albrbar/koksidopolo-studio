from PIL import Image, ImageDraw, ImageFont, ImageFilter
SRC='/home/user/ep1/src/'
W,H=1080,1920
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
GOLD=(214,180,110); CREAM=(240,228,200)

def cover(path, fx=0.5, fy=0.5, zoom=1.0):
    im=Image.open(path).convert('RGB')
    w,h=im.size; r=W/H
    cw,ch=(h*r,h) if w/h>r else (w,w/r)
    cw,ch=cw/zoom,ch/zoom
    x=min(max(fx*w-cw/2,0),w-cw); y=min(max(fy*h-ch/2,0),h-ch)
    return im.crop((int(x),int(y),int(x+cw),int(y+ch))).resize((W,H),Image.LANCZOS)

def caption(im, lines):
    d=ImageDraw.Draw(im,'RGBA')
    d.rectangle((0,H-420,W,H),fill=(0,0,0,150))
    y=H-340
    for t,s,c in lines:
        f=ImageFont.truetype(F,s)
        d.text((W/2,y),t,font=f,fill=c,anchor='mm',direction='rtl',language='ar')
        y+=int(s*1.6)
    return im

def card(lines, out):
    im=Image.new('RGB',(W,H),(8,6,5))
    d=ImageDraw.Draw(im)
    tot=sum(int(s*1.6) for _,s,_ in lines); y=(H-tot)/2
    for t,s,c in lines:
        f=ImageFont.truetype(F,s)
        d.text((W/2,y+s*0.8),t,font=f,fill=c,anchor='mm',direction='rtl',language='ar')
        y+=int(s*1.6)
    im.save(out)

hero=SRC+'1000164334_w_jygM.jpg'
out={}
out['c2_01']=caption(cover(hero,0.5,0.22,1.4),[('صائد الشيطان',64,CREAM)])
card([('Cacciadiabolo',84,GOLD),('أي صائد الشيطان',60,CREAM)],'c2_02.png')
out['c2_03']=caption(cover(SRC+'1000164341_ou_9f1.png',0.5,0.5,1.0),[('الجزائر ← فورمنتيرا ← تونس ← عنابة',40,CREAM)])
out['c2_04']=caption(cover(SRC+'1000164335_H0EgzD.jpg',0.5,0.5,1.0),[('فورمنتيرا',60,CREAM)])
card([('أيدن ريس',96,GOLD),('ت. 1535',60,CREAM)],'c2_05.png')
out['c2_06']=caption(cover(hero,0.5,0.78,1.3),[('لقب واحد',64,CREAM)])
card([('لقب واحد…',80,GOLD),('ورجلان مختلفان على الأرجح',52,CREAM)],'c2_07.png')
out['c2_08']=caption(cover(SRC+'s336.jpg',0.5,0.5,1.0),[('عنابة',64,CREAM)])
out['c2_09']=caption(cover(hero,0.5,0.5,1.0),[('كوكسيدوبولو',70,GOLD)])
for k,im in out.items():
    if k!='c2_01': im.save(k+'.png')
import shutil
for n in ['c2_02','c2_05','c2_07']: pass
print('ok')
