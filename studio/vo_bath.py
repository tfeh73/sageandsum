from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, json
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=[("One bottle of water a day did this.",1.35),
("Week one. Seven bottles. The duck hasn't moved.",1.2),
("A month in, he's floating.",1.15),
("Late May. Half full.",1.15),
("Twelfth of October. The bath is full.",1.15),
("And you're still buying bottles.",1.15),
("One year. Five hundred and forty-seven euros fifty.",1.15),
("Same water, from the tap?",1.1),
("About fifty cents.",1.0),
("So buy one good bottle. And refill it.",1.15),
("The duck is fine, by the way.",1.15)]
D=[]
for i,(t,s) in enumerate(L):
    a,sr=k.create(t,voice='bm_george',speed=s,lang='en-gb')
    n=np.where(np.abs(a)>.01)[0];a=a[max(0,n[0]-400):n[-1]+1500];sf.write(f'vo/{i}.wav',a,sr);D.append(round(len(a)/sr,2));print(i,D[-1],t)
json.dump(D,open('vo/len.json','w'))
