from kokoro_onnx import Kokoro
import soundfile as sf, numpy as np
k=Kokoro('kokoro-v1.0.onnx','voices-v1.0.bin')
L=[("How tall is your coffee habit?",1.15),("One coffee, every workday. Three euros fifty.",1.2),("After a month, it's taller than your front door.",1.2),("Ten weeks? That's a giraffe.",1.15),("A whole year? Two hundred and sixty cups. About nine floors high.",1.2),("That's nine hundred and ten euros.",1.1),("So... quit coffee?",1.05),("Or find seventy-six euros a month in your bills. Once.",1.15),("Same nine hundred and ten.",1.1),("One decision, instead of two hundred and sixty.",1.15),("Keep the coffee.",1.05)]
for i,(t,s) in enumerate(L):
    a,sr=k.create(t,voice='af_heart',speed=s,lang='en-us')
    n=np.where(np.abs(a)>.01)[0];a=a[max(0,n[0]-400):n[-1]+1500];sf.write(f'vo/{i}.wav',a,sr);print(i,round(len(a)/sr,2),t)
