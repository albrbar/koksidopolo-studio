from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CREAM=(240,228,200); GOLD=(214,180,110)
im=Image.open('/home/user/Attachments/1000164337_0Hx2x_.jpg').convert('RGB')
im=im.crop((0,573,1080,2059))
w,h=im.size; r=W/H; cw=h*r
x=min(max(0.62*w-cw/2,0),w-cw)
im=im.crop((int(x),0,int(x+cw),h)).resize((W,H),Image.LANCZOS)
d=ImageDraw.Draw(im,'RGBA')
lines=[('الجزائر، 1518',60,GOLD),('استشهاد الأخ الأكبر بابا عروج',52,CREAM),('صرخة كوكسيدوبولو... لحظة حزينة',46,CREAM)]
d.rectangle((0,H-330,W,H),fill=(0,0,0,170))
y=H-270
for t,s,c in lines:
    f=ImageFont.truetype(F,s)
    d.text((W/2,y),t,font=f,fill=c,anchor='mm',direction='rtl',language='ar')
    y+=int(s*1.6)
im.save('c2_10.png'); print('ok')
