from transformers import VitsModel, AutoTokenizer
import torch, scipy.io.wavfile as w, numpy as np
from data import subs
ONLY=[]
m=VitsModel.from_pretrained("facebook/mms-tts-ara"); t=AutoTokenizer.from_pretrained("facebook/mms-tts-ara")
m.config.speaking_rate=0.9; m.config.noise_scale=0.6
for j,(a,b,txt) in enumerate(subs):
    clean=txt.replace('«','').replace('»','').replace('...','،')
    for k,v in {'1510':'ألف وخمسمئة وعشرة','1518':'ألف وخمسمئة وثمانية عشر','1531':'ألف وخمسمئة وواحد وثلاثين','1530':'ألف وخمسمئة وثلاثين','1536':'ألف وخمسمئة وستة وثلاثين','1551':'ألف وخمسمئة وواحد وخمسين'}.items(): clean=clean.replace(k,v)
    if not any(c.isdigit() for c in txt) and j not in ONLY: continue
    torch.manual_seed(1)
    x=t(clean,return_tensors="pt")
    with torch.no_grad(): o=m(**x).waveform[0].numpy()
    w.write(f"vo/{j:02d}.wav",16000,(o/np.abs(o).max()*0.9).astype(np.float32))
    print(j,round(len(o)/16000,1),b-a,flush=True)
