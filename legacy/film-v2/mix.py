import numpy as np, subprocess, json
from data import subs
SR=48000; T=332; N=T*SR
def load(path,speed=1.0):
    af=f"atempo={speed}," if speed!=1 else ""
    raw=subprocess.run(['ffmpeg','-loglevel','error','-i',path,'-af',af+'aresample=48000','-ac','2','-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.float32).reshape(-1,2).copy()
def S(n): return f'sfx/{n}.mp3'
def Gn(n): return f'gen/{n}.wav'
bed=np.zeros((N,2),np.float32); fx=np.zeros((N,2),np.float32); nar=np.zeros((N,2),np.float32)
def place(buf,path,t,db=0,fin=0.05,fout=0.3,dur=None,pan=0.0,speed=1.0,loop=False):
    a=load(path,speed)
    if loop and dur:
        reps=int(np.ceil(dur*SR/len(a)))+1; xf=int(0.5*SR)
        out=a.copy()
        for _ in range(reps):
            r=np.linspace(0,1,xf)[:,None]
            out=np.concatenate([out[:-xf], out[-xf:]*(1-r)+a[:xf]*r, a[xf:]])
            if len(out)>dur*SR: break
        a=out
    if dur: a=a[:int(dur*SR)]
    n=len(a); fi=max(1,int(fin*SR)); fo=max(1,int(fout*SR))
    env=np.ones(n,np.float32); env[:min(fi,n)]=np.linspace(0,1,min(fi,n)); env[-min(fo,n):]*=np.linspace(1,0,min(fo,n))
    g=10**(db/20); a=a*env[:,None]*g
    a=a*np.array([1-max(0,pan),1+min(0,pan)],np.float32)
    s=int(t*SR); e=min(N,s+n); buf[s:e]+=a[:e-s]
# ---------- narration placement
lines=[]; prev=0
shot_bounds=[0,20,60,85,110,155,190,230,260,290,310,332]
for j,(a,b,txt) in enumerate(subs):
    path=f'vo48/{j:02d}.wav'; d=len(load(path))/SR; sp=1.0
    if j==23: sp=1.15; d/=sp
    st=max(a,prev+0.6); lines.append((round(st,2),round(st+d,2),txt)); prev=st+d
    place(nar,path,st,0,0.01,0.05,speed=sp)
json.dump(lines,open('lines.json','w'),ensure_ascii=False)
for l in lines: print(l[0],l[1])
# ---------- beds (ambience)
place(bed,S('tension-drone-01'),0,-14,2,3,dur=20,loop=True)
place(bed,Gn('waves'),3,-20,4,2,dur=17,loop=True)
place(fx,S('cinematic-boom-01'),18.8,-4)
# 334 harbor
place(bed,S('owner-continuous-20260922-ocean-arriving-ships-composite'),20,-8,1.5,2,dur=41,loop=True)
place(bed,Gn('waves'),20,-10,1,2,dur=41,loop=True)
for t,pn in [(21.5,-0.4),(29,0.5),(38,-0.2),(47,0.4),(55,-0.5)]: place(fx,Gn('seagulls'),t,-9,0.5,1.5,dur=5,pan=pn)
place(fx,S('rope-release-01'),33,-12); place(fx,S('rowing-oar-stroke-01'),41,-12)
place(fx,S('war-drum-01'),52,-8); place(fx,S('war-drum-01'),55.6,-6)
place(fx,S('transition-riser-01'),57.8,-6)
# 335/336 naval battle 60-110
place(fx,S('reveal-impact-01'),59.7,-2)
place(bed,Gn('naval'),59.8,-6,0.3,2,dur=51,loop=True)
place(bed,Gn('swords'),62,-10,1,2,dur=47,loop=True)
place(fx,Gn('warcry'),60.5,-4,0.2,1.5)
place(fx,S('angry-crowd-01'),66,-9,pan=-0.3); place(fx,S('crowd-chant-01'),78,-12,pan=0.3)
for t in [64,71.5,76,92,101]: place(fx,S('shotgun-01'),t,-10,pan=np.random.uniform(-.5,.5))
for t in [68,82,95,104]: place(fx,S('arrow-flyby-01'),t,-8,pan=np.random.uniform(-.6,.6))
for t in [73,89,97]: place(fx,S('body-fall-01'),t,-10)
place(fx,S('short-video-whoosh-01'),84.6,-3); place(fx,S('short-video-impact-01'),85,-4)
for k,t in enumerate(np.arange(62,108,2.9)): place(fx,S('war-drum-01'),t,-11 if k%2 else -9,dur=3)
place(fx,S('dun-dun-dun-01'),105.5,-8)
# 337 Tlemcen 110-155
place(bed,Gn('siege'),110,-9,2,2,dur=45,loop=True)
place(bed,S('hollow-metallic-dark-horror-drone-01'),110,-14,2,2,dur=45,loop=True)
place(fx,S('angry-crowd-01'),112,-10); place(fx,S('chainmail-01'),118,-10)
for t in [114,120,131]: place(fx,S('knife-stab-01'),t,-12)
place(fx,S('crowd-groan-01'),126.2,-6); place(fx,S('body-fall-01'),126.8,-5)
place(fx,S('choir-aah-01'),127.5,-8,0.8,2); place(fx,S('choir-aah-03'),133,-10,1,2)
place(fx,S('horror-heartbeat-34'),138,-12,1,2)
# 341 tent 155-190
place(bed,S('gentle-fire-crackling-01'),155,-10,1.5,2,dur=35,loop=True)
place(bed,S('night-ambience-01'),155,-16,2,2,dur=35,loop=True)
place(bed,S('horror-wind-whisper-04'),160,-18,2,2,dur=20,loop=True)
place(fx,S('war-drum-01'),186,-12)
# 342 Tajura 190-230
place(bed,S('busy-market-crowd-murmur-walla-01'),190,-14,2,2,dur=40,loop=True)
place(bed,Gn('waves'),190,-13,2,2,dur=40,loop=True)
for t,pn in [(193,0.4),(203,-0.4),(214,0.2),(224,-0.3)]: place(fx,Gn('seagulls'),t,-12,0.5,1.5,dur=4,pan=pn)
place(fx,S('growth-d772c1943dfa5bcb99988283-retry'),199,-14,pan=0.5)
place(fx,S('angelic-choir-01'),216,-14,1,2)
place(fx,S('transition-riser-01'),227.8,-8)
# 343/344 Burj al-Qaid 230-290
place(bed,S('night-ambience-01'),229.5,-14,1,2,dur=60,loop=True)
place(bed,Gn('siege'),230,-7,0.5,3,dur=32,loop=True)
place(bed,Gn('swords'),233,-12,1,2,dur=27,loop=True)
place(fx,S('cinematic-boom-01'),229.8,-4)
place(fx,S('marching-footsteps-01'),242.5,-9)
for t in [236,240,246,251]: place(fx,S('shotgun-01'),t,-9,pan=np.random.uniform(-.5,.5))
place(fx,Gn('warcry'),244,-9)
place(fx,S('rock-crumbling-01'),256.5,-3); place(fx,S('impact-slam-35'),256.6,-4)
place(fx,S('growth-9b53f5481cd04fc4967e5323-part-1-v2'),261,-8)  # exertion breathing
place(fx,S('horror-heartbeat-34'),262,-8,0.5,2,dur=22,loop=True)
place(bed,S('blizzard-wind-01'),262,-18,2,3,dur=28,loop=True)
place(fx,S('choir-aah-03'),275,-12,1,3)
# 290-310 epilogue
place(bed,Gn('waves'),289,-9,3,3,dur=22,loop=True)
for t,pn in [(292,0.3),(301,-0.3)]: place(fx,Gn('seagulls'),t,-12,0.8,1.5,dur=5,pan=pn)
place(fx,S('angelic-choir-01'),297,-9,1,3); place(fx,S('choir-aah-01'),302,-10,1,3)
# end 310-332
place(fx,S('war-drum-01'),309.8,-5); place(fx,S('cinematic-boom-01'),310.2,-5)
place(bed,S('tension-drone-01'),310,-15,2,5,dur=22,loop=True)
place(fx,S('logo-reveal-01'),313,-12)
# ---------- ducking
env=np.abs(nar).max(1); k=int(0.25*SR)
env=np.convolve(env,np.ones(k)/k,'same'); duck=1-0.6*np.clip(env/0.05,0,1)
duckfx=1-0.35*np.clip(env/0.05,0,1)
mix_n=bed*duck[:,None]+fx*duckfx[:,None]+nar*1.0
mix_m=bed+fx
for name,m in [('mix_narr',mix_n),('mix_music',mix_m)]:
    m=m/ max(1e-6,np.abs(m).max())*0.89
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af','loudnorm=I=-16:TP=-1.5:LRA=11','-ar','48000',f'{name}.wav'],input=m.astype(np.float32).tobytes())
print('ok')
