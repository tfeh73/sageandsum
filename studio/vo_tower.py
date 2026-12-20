from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np, json
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=[("You work for your rent until the eleventh of May.",1.2),
("Every window is a day's pay. Rent takes nine hundred out of twenty-five hundred.",1.3),
("Then groceries move in. They're here until July.",1.25),
("Bills and insurance hang around for the rest of the summer.",1.25),
("Getting to work eats September.",1.2),
("And the fun stuff parties right into December.",1.2),
("So this is you. Twenty-nine days, on the top floor.",1.2),
("Now kick out one fifty-euro bill.",1.2),
("That's a week back. So who are you kicking out?",1.25),
("Anyway, happy new year. Rent's here.",1.15)]
D=[]
for i,(t,s) in enumerate(L):
    a,sr=k.create(t,voice='bm_george',speed=s,lang='en-gb')
    n=np.where(np.abs(a)>.01)[0];a=a[max(0,n[0]-400):n[-1]+1500];sf.write(f'vo/{i}.wav',a,sr);D.append(round(len(a)/sr,2));print(i,D[-1],t)
json.dump(D,open('vo/len.json','w'));print(sum(D))
