from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CREAM=(240,228,200); GOLD=(214,180,110)
im=Image.open('/home/user/Attachments/1000164342_4ULMTn.png').convert('RGB')
w,h=im.size; r=W/H
cw,ch=(h*r,h) if w/h>r else (w,w/r)
x=min(max(0.5*w-cw/2,0),w-cw); y0=min(max(0.5*h-ch/2,0),h-ch)
im=im.crop((int(x),int(y0),int(x+cw),int(y0+ch))).resize((W,H),Image.LANCZOS)
d=ImageDraw.Draw(im,'RGBA')
items=[('سنة ١٥٣٠',60,GOLD),
 ('كلّف خير الدين بربروسا نائبه خير الدين قرمان (كوكسيدوبولو)',42,CREAM),
 ('لمرافقة الأمير رشيد الحفصي إلى تاجوراء',42,CREAM),
 ('بطلب من أهل طرابلس الغرب',42,CREAM),
 ('ومعهم جيش من المغاربة والعرب والترك',42,CREAM),
 ('وكوّنا جيشاً من أهل البلد',42,CREAM)]
rows=[]
for t,s,c in items:
    f=ImageFont.truetype(F,s); cur=''
    for wd in t.split(' '):
        tt=(cur+' '+wd).strip()
        if d.textlength(tt,font=f,direction='rtl',language='ar')>W*0.9 and cur:
            rows.append((cur,s,c)); cur=wd
        else: cur=tt
    rows.append((cur,s,c))
lh=lambda s:int(s*1.55)
tot=sum(lh(s) for _,s,_ in rows)
top=110
d.rectangle((0,top-50,W,top+tot+30),fill=(0,0,0,170))
y=top
for t,s,c in rows:
    f=ImageFont.truetype(F,s)
    d.text((W/2,y+s*0.5),t,font=f,fill=c,anchor='mm',direction='rtl',language='ar')
    y+=lh(s)
im.save('c2_12.png'); print('ok', len(rows), top+tot)
