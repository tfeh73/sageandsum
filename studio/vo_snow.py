from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, json
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=[("Every week, this snowball gets one euro more.",1.3),
("Week one, one euro. The penguin's not impressed.",1.2),
("Week ten, you've saved fifty-five.",1.15),
("Halfway through, three hundred and fifty-one. And a snowman.",1.2),
("Week fifty-two. One thousand three hundred and seventy-eight euros.",1.2),
("But December's a climb. Two hundred and two euros in four weeks.",1.2),
("So do it backwards.",1.1),
("Start at fifty-two, end at one.",1.15),
("Now December costs ten.",1.1),
("Same total. Much better skiing.",1.15),
("Week one is fifty-two euros though. Sorry.",1.15)]
D=[]
for i,(t,s) in enumerate(L):
    a,sr=k.create(t,voice='bm_george',speed=s,lang='en-gb')
    n=np.where(np.abs(a)>.01)[0];a=a[max(0,n[0]-400):n[-1]+1500];sf.write(f'vo/{i}.wav',a,sr);D.append(round(len(a)/sr,2));print(i,D[-1],t)
json.dump(D,open('vo/len.json','w'))
