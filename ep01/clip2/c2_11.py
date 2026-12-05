from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CREAM=(240,228,200); GOLD=(214,180,110)
im=Image.open('/home/user/Attachments/1000164341_c3Lbuo.png').convert('RGB')
w,h=im.size; r=W/H
cw,ch=(h*r,h) if w/h>r else (w,w/r)
x=min(max(0.5*w-cw/2,0),w-cw); y0=min(max(0.5*h-ch/2,0),h-ch)
im=im.crop((int(x),int(y0),int(x+cw),int(y0+ch))).resize((W,H),Image.LANCZOS)
d=ImageDraw.Draw(im,'RGBA')
lines=[('بعد وفاة بابا عروج',58,GOLD),('بايع الرفاق كوكسيدوبولو',56,CREAM),('ليكون القائد الجديد',56,CREAM),('وهو خير الدين بربروسا',56,CREAM)]
tot=sum(int(s*1.6) for _,s,_ in lines)
top=H-tot-120
d.rectangle((0,top-40,W,H),fill=(0,0,0,170))
y=top
for t,s,c in lines:
    f=ImageFont.truetype(F,s)
    d.text((W/2,y+s*0.5),t,font=f,fill=c,anchor='mm',direction='rtl',language='ar')
    y+=int(s*1.6)
im.save('c2_11.png'); print('ok', im.size)
