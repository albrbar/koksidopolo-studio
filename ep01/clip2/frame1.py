from PIL import Image, ImageDraw, ImageFont
import importlib.util
spec=importlib.util.spec_from_file_location('b','/home/user/ep1/clip2/build.py')
src=open('/home/user/ep1/clip2/build.py').read().split("hero=SRC")[0]
exec(src)
hero='/home/user/Attachments/1000164334_ilRoYg.jpg'
im=cover(hero,0.5,0.22,1.4)
d=ImageDraw.Draw(im,'RGBA')
lines=['كوكسيدوبولو كما سمّاه فرسان مالطا في كتاب فيرتوت',
       'سنة ١٥١٠ في جربة، عندما اشتبك مع فرسان مالطا',
       'وأخذ منهم ٣ سفن حربية هو ورفاقه من رفاق الأخوين بربروسا',
       'رفاقه: إسكندر ريس ورفيقه، وشاس ديابل، وسنان ريس، يقودهم بابا عروج الأخ الأكبر لخير الدين بربروسا']
f=ImageFont.truetype(F,34)
# wrap to width
wrapped=[]
for ln in lines:
    words=ln.split(' '); cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f,direction='rtl',language='ar')>W*0.86 and cur:
            wrapped.append(cur); cur=w
        else: cur=t
    wrapped.append(cur)
bar_h=len(wrapped)*56+60
d.rectangle((0,H-bar_h-60,W,H),fill=(0,0,0,170))
y=H-bar_h-30+28
for t in wrapped:
    d.text((W/2,y),t,font=f,fill=CREAM,anchor='mm',direction='rtl',language='ar')
    y+=56
im.save('/home/user/ep1/clip2/c2_01.png')
print('ok')
