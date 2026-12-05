from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
CREAM=(240,228,200); GOLD=(214,180,110)
im=Image.new('RGB',(W,H),(8,6,5))
d=ImageDraw.Draw(im)
items=[('كوكسيدوبولو',92,GOLD),
 ('شيطان تاجوراء المرعب',66,CREAM),
 ('هكذا سمّاه فرسان مالطا',50,CREAM)]
tot=sum(int(s*1.6) for _,s,_ in items); y=(H-tot)/2
for t,s,c in items:
    f=ImageFont.truetype(F,s)
    d.text((W/2,y+s*0.8),t,font=f,fill=c,anchor='mm',direction='rtl',language='ar')
    y+=int(s*1.6)
im.save('c2_15.png'); print('ok')
