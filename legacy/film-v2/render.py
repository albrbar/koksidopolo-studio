import numpy as np, cv2, subprocess, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from multiprocessing import Pool
W,H,FPS=1920,1080,25
import os; U=os.environ.get('KS_IMAGES','images/')
IMG={'334':U+'caad219d-1000164334.jpg','335':U+'c64646bd-1000164335.jpg','336':U+'15c31867-1000164336.jpg',
 '337':'build/337crop.png','341':U+'00e1c881-1000164341.png','342':U+'41e2a4f7-1000164342.png',
 '343':U+'4f228e6c-1000164343.png','344':U+'4dbb74d3-1000164344.png'}
F='fonts/Amiri-Bold.ttf'
# shot: key, dur S, trans-out (type,d), motion params
SHOTS=[
 dict(k='open',S=20,tr=('fade',1.5)),
 dict(k='334',S=40,tr=('fadewhite',0.6),cam=dict(z=(1.0,1.10),dx=(-25,25),dy=(0,0),par=28),fx=['fog','grain'],grade=(1.0,1.0,1.0)),
 dict(k='335',S=25,tr=('smoothleft',0.5),cam=dict(z=(1.04,1.12),dx=(30,-30),dy=(0,-10),par=40),fx=['embers','smoke','shake','grain']),
 dict(k='336',S=25,tr=('fadeblack',1.0),cam=dict(z=(1.12,1.03),dx=(0,0),dy=(-20,20),par=40),fx=['embers','smoke','shake','grain']),
 dict(k='337',S=45,tr=('fadeblack',1.2),cam=dict(z=(1.0,1.12),dx=(-60,40),dy=(0,0),par=35),fx=['embers','smoke','grain'],grade=(1.0,0.97,0.92)),
 dict(k='341',S=35,tr=('fade',1.5),cam=dict(z=(1.03,1.10),dx=(0,0),dy=(70,-50),par=25),fx=['lamp','grain']),
 dict(k='342',S=40,tr=('fadeblack',1.0),cam=dict(z=(1.06,1.06),dx=(-70,60),dy=(0,0),par=30),fx=['grain'],grade=(1.04,1.0,0.94)),
 dict(k='344',S=30,tr=('fade',1.2),cam=dict(z=(1.0,1.08),dx=(15,-15),dy=(0,0),par=35),fx=['embers','smoke','shake','grain']),
 dict(k='343',S=30,tr=('fadeblack',2.0),cam=dict(z=(1.05,1.22),dx=(0,0),dy=(10,-60),par=40),fx=['embers','ash','grain'],grade=(0.95,0.9,0.9)),
 dict(k='334',S=20,tr=('fade',1.5),cam=dict(z=(1.10,1.0),dx=(0,0),dy=(0,0),par=20),fx=['fog','grain'],grade=(0.6,0.62,0.7),tag='d'),
 dict(k='end',S=22,tr=None),
]
def card_img(lines):
    im=Image.new('RGB',(W,H),(8,6,5)); d=ImageDraw.Draw(im)
    tot=sum(90 if s>50 else 66 for _,s,_ in lines); y=H/2-tot/2+40
    for t,s,c in lines:
        d.text((W/2,y),t,font=ImageFont.truetype(F,s),fill=c,anchor='mm',direction='rtl',language='ar'); y+=90 if s>50 else 66
    return np.asarray(im).astype(np.float32)/255
G=(214,180,110); C=(240,228,200); Sx=(165,155,135)
RIGHTS='جميع الحقوق محفوظة © مؤسسة قمت – د. رجب البربار'
CARDS={'open':[('دراما تاريخية مستوحاة من أحداث حقيقية',64,G),('هذه الشخصية مستوحاة من قائد تاجوراء الذي ذكرته المصادر (1531–1536)،',44,C),('وما عدا ذلك تصوّر فني.',44,C)],
 'end':[('كوكسيدوبولو: شيطان تاجوراء',92,G),('دراما تاريخية مستوحاة من أحداث حقيقية',46,C),('إنتاج مؤسسة قُمّت الثقافية الاجتماعية',46,C),('',20,C),('اللوحات تصوّر فني ولا تمثّل ملامح شخصيات حقيقية.',36,Sx),(RIGHTS,36,Sx)]}
def label():
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.text((W-40,30),'تصوّر فني',font=ImageFont.truetype(F,30),fill=(235,225,205,200),anchor='ra',direction='rtl',language='ar',stroke_width=2,stroke_fill=(0,0,0,160))
    a=np.asarray(im).astype(np.float32)/255; return a[...,:3],a[...,3:]
def vignette():
    y,x=np.mgrid[0:H,0:W]; r=np.sqrt(((x-W/2)/(W/2))**2+((y-H/2)/(H/2))**2)
    return (1-0.45*np.clip(r-0.55,0,1)**1.5)[...,None].astype(np.float32)
def noise_tex(seed,w=2600,h=1500,s=60):
    rng=np.random.default_rng(seed); n=rng.random((h//8,w//8)).astype(np.float32)
    n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); n=cv2.GaussianBlur(n,(0,0),s)
    n=(n-n.min())/(n.max()-n.min()); return n
def ease(t): return t*t*(3-2*t)
def render(idx):
    sh=SHOTS[idx]; d=sh['tr'][1] if sh['tr'] else 0; L=sh['S']+d; N=int(round(L*FPS))
    out=f'clips/{idx:02d}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    rng=np.random.default_rng(idx)
    if sh['k'] in CARDS:
        base=card_img(CARDS[sh['k']])
        for f in range(N):
            t=f/FPS; a=min(1,t/1.5)*(1 if sh['tr'] is None else 1)
            if sh['tr'] is None: a*=min(1,(L-t)/2)
            fr=base*a; p.stdin.write((np.clip(fr,0,1)*255).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait(); return out
    src=Image.open(IMG[sh['k']]).convert('RGB'); dep=Image.open(f"depth/{sh['k']}.png").convert('L')
    ph=int(H*1.14); pw=int(src.width*ph/src.height)
    img=np.asarray(src.resize((pw,ph),Image.LANCZOS)).astype(np.float32)/255
    D=np.asarray(dep.resize((pw,ph))).astype(np.float32)/255; D=cv2.GaussianBlur(D,(0,0),3); D=(D-D.min())/(D.max()-D.min()+1e-6)
    gr=np.array(sh.get('grade',(1,1,1)),np.float32); img=img*gr
    # background
    bg=cv2.resize(img,(int(W*1.25),int(W*1.25*ph/pw)) if pw/ph<W/H else (int(H*1.25*pw/ph),int(H*1.25)))
    bg=cv2.GaussianBlur(bg,(0,0),35)*0.38
    yy,xx=np.mgrid[0:ph,0:pw].astype(np.float32); cx,cy=pw/2,ph/2
    cam=sh['cam']; vig=vignette(); lab,laba=label()
    fog=noise_tex(idx) if set(sh['fx'])&{'fog','smoke'} else None
    # particles
    NP=140 if 'embers' in sh['fx'] else (90 if 'ash' in sh['fx'] else 0)
    P=np.stack([rng.uniform(0,W,NP),rng.uniform(0,H,NP),rng.uniform(-0.6,0.6,NP),rng.uniform(-2.2,-0.6,NP),rng.uniform(1,3.2,NP),rng.uniform(0,6.28,NP)],1) if NP else None
    shx=shy=0.0
    for f in range(N):
        t=f/max(1,N-1); e=ease(t)
        z=cam['z'][0]+(cam['z'][1]-cam['z'][0])*e
        dx=cam['dx'][0]+(cam['dx'][1]-cam['dx'][0])*e; dy=cam['dy'][0]+(cam['dy'][1]-cam['dy'][0])*e
        par=cam['par']*(e-0.5)*2
        # depth-aware: near pixels move more with camera translate and extra zoom
        zz=z*(1+0.04*D*e)
        mx=cx+(xx-cx)/zz - D*par*np.sign(cam['dx'][1]-cam['dx'][0]+1e-9)*0.6 - dx*0.3
        my=cy+(yy-cy)/zz - D*par*0.15 - dy*0.3
        fr=cv2.remap(img,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        if 'lamp' in sh['fx']:
            fl=1+0.06*math.sin(f*0.9)+0.04*math.sin(f*2.3+1)+0.03*rng.standard_normal()
            g=np.exp(-(((xx-pw*0.5)/(pw*0.28))**2+((yy-ph*0.13)/(ph*0.22))**2))[...,None]
            fr=fr*(0.94+0.06*fl)+g*np.array([0.35,0.2,0.05],np.float32)*0.25*fl
        # compose
        bgx=int((bg.shape[1]-W)/2 - dx*0.15); bgy=int((bg.shape[0]-H)/2)
        frame=bg[max(0,bgy):max(0,bgy)+H, max(0,bgx):max(0,bgx)+W].copy()
        if frame.shape[:2]!=(H,W): frame=cv2.resize(frame,(W,H))
        if 'shake' in sh['fx']:
            shx=0.85*shx+rng.normal(0,1.4); shy=0.85*shy+rng.normal(0,1.4)
        ox=int((W-pw)/2+shx); oy=int((H-ph)/2+shy)
        x0,y0=max(0,ox),max(0,oy); x1,y1=min(W,ox+pw),min(H,oy+ph)
        frame[y0:y1,x0:x1]=fr[y0-oy:y1-oy,x0-ox:x1-ox]
        # soft edges of painting
        if pw<W:
            for side in (x0,x1):
                a0=max(0,side-30); a1=min(W,side+30)
                frame[:,a0:a1]=cv2.GaussianBlur(frame[:,a0:a1],(0,0),8)
        if fog is not None:
            sx=int((f*1.2)%600); sy=int(100+30*math.sin(f/90))
            fg=fog[sy:sy+H, sx:sx+W][...,None]
            amt=0.10 if 'fog' in sh['fx'] else 0.16
            col=np.array([0.75,0.72,0.7],np.float32) if 'fog' in sh['fx'] else np.array([0.35,0.3,0.28],np.float32)
            frame=frame*(1-amt*fg)+col*amt*fg
        if P is not None:
            lay=np.zeros((H,W,3),np.float32)
            P[:,0]+=P[:,2]+0.4*np.sin(f/20+P[:,5]); P[:,1]+=P[:,3]
            P[P[:,1]<-10,1]=H+10
            for x,y,_,_,s,ph_ in P:
                b=0.6+0.4*math.sin(f*0.3+ph_)
                c=(1.0*b,0.55*b,0.15*b) if 'embers' in sh['fx'] else (0.6*b,0.6*b,0.6*b)
                cv2.circle(lay,(int(x),int(y)),int(s),c,-1,lineType=cv2.LINE_AA)
            lay=lay+cv2.GaussianBlur(lay,(0,0),4)*1.5
            frame=1-(1-frame)*(1-np.clip(lay,0,1)*0.85)
        frame=frame*vig
        if 'grain' in sh['fx']: frame=frame+rng.normal(0,0.012,(H,W,1)).astype(np.float32)
        frame=frame*(1-laba)+lab*laba
        p.stdin.write((np.clip(frame,0,1)*255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); return out
if __name__=='__main__':
    import os; os.makedirs('clips',exist_ok=True)
    ids=[int(a) for a in sys.argv[1:]] or list(range(len(SHOTS)))
    with Pool(4) as pool:
        for o in pool.imap_unordered(render,ids): print(o,flush=True)
