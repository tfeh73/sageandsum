from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=[("Your salary is a video game. Can you reach day thirty?",1.2),("Level one. Rent hits first.",1.2),("Then energy, insurance, and your phone.",1.25),("More than half your life bar. Gone on day one.",1.2),("Fifty euros a day feels fine.",1.2),("Until day twenty-four.",1.1),("Game over.",1.05),("Retry. Same salary. Same rent.",1.2),("But first, two hundred goes into savings.",1.2),("And every day gets a limit. Thirty-two euros.",1.2),("Day thirty. Level clear!",1.15),("Play it for a year, and you've got two thousand four hundred.",1.2),("Your turn. Press start.",1.15)]
for i,(t,s) in enumerate(L):
    a,sr=k.create(t,voice='af_heart',speed=s,lang='en-us')
    n=np.where(np.abs(a)>.01)[0];a=a[max(0,n[0]-400):n[-1]+1500];sf.write(f'vo/{i}.wav',a,sr);print(i,round(len(a)/sr,2),t)
