import torch, scipy.io.wavfile as w, time
from diffusers import AudioLDMPipeline
torch.set_num_threads(4)
p=AudioLDMPipeline.from_pretrained("cvssp/audioldm-s-full-v2",torch_dtype=torch.float32)
neg="low quality, music, speech, distorted"
jobs=[("seagulls","Seagulls crying over calm ocean waves at a harbor, sea breeze, realistic field recording",15),
("waves","Gentle ocean waves breaking on a rocky shore at dusk, realistic",15),
("naval","Naval battle at sea, wooden ships creaking, cannon fire, men shouting, swords clashing, waves crashing",15),
("swords","Many steel swords clashing in a fierce medieval battle, metal impacts, men grunting",15),
("warcry","A large army of men shouting a war cry and charging into battle",8),
("siege","Night siege battle, musket shots, explosions, fire crackling, men screaming, stones falling",15),
("crowd","Crowd of men murmuring in an outdoor town square, wind, distant sea",15),
("wounded","A wounded warrior groaning in pain, heavy breathing, distant battle fading",8)]
for name,prompt,d in jobs:
    t=time.time()
    a=p(prompt,negative_prompt=neg,num_inference_steps=150,audio_length_in_s=d,num_waveforms_per_prompt=1,generator=torch.Generator().manual_seed(7)).audios[0]
    w.write(f"gen/{name}.wav",16000,a); print(name,round(time.time()-t),flush=True)
