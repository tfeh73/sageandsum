from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, json
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=[("This jumper isn't coming off until twenty twenty-nine.",1.25),
("It's eight hundred euros of presents, on a credit card.",1.3),
("Every payment pulls out some wool. Thirty euros a month.",1.25),
("But the interest knits almost thirteen back in.",1.25),
("So it's July, and you're still wearing Christmas.",1.25),
("Thirty-five months, and two hundred and forty-eight euros of extra wool.",1.3),
("Now pull eighty a month instead.",1.2),
("It's gone by November, and the extra is only seventy-eight.",1.25),
("He's a bit chilly. But it's paid.",1.15)]
D=[]
for i,(t,s) in enumerate(L):
    a,sr=k.create(t,voice='bm_george',speed=s,lang='en-gb')
    n=np.where(np.abs(a)>.01)[0];a=a[max(0,n[0]-400):n[-1]+1500];sf.write(f'vo/{i}.wav',a,sr);D.append(round(len(a)/sr,2));print(i,D[-1],t)
json.dump(D,open('vo/len.json','w'))
