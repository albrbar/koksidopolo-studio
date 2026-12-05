from transformers import VitsModel, AutoTokenizer
import torch, scipy.io.wavfile as w
m=VitsModel.from_pretrained("facebook/mms-tts-ara"); t=AutoTokenizer.from_pretrained("facebook/mms-tts-ara")
x=t("في بحرٍ لا يعرف الهدنة، يولد اسمٌ يخشاه الخصوم قبل أن يروا وجه صاحبه.",return_tensors="pt")
with torch.no_grad(): o=m(**x).waveform
w.write("tts_test.wav",m.config.sampling_rate,o[0].numpy())
print(m.config.sampling_rate,o.shape)
