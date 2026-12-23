import os, json, soundfile as sf, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(D)
from kokoro_onnx import Kokoro
k = Kokoro(f'{ROOT}/kokoro/kokoro-v1.0.onnx',f'{ROOT}/kokoro/voices-v1.0.bin')
lines = [
 "If you strap a jet engine to Grandma's rocking chair, she gets to bingo in five seconds.",
 "Except the chair just slides across the yard... and smashes right through the fence.",
 "So Jake bolts on two wings and a tail. And it lifts off!",
 "But up there, Grandma can't see a thing. The wind blows her glasses away.",
 "So Jake builds a pointy nose and a windshield. Now she can see.",
 "At the bingo hall, three more grandmas want a ride.",
 "Jake stretches the body and bolts in three more rocking chairs.",
 "But one engine can barely pull them... so he adds a second one.",
 "Up high it's freezing. So the plane gets walls, windows and a heater.",
 "Landing on rocking chair legs? Bad idea. Jake installs real landing gear.",
 "Then the grandmas get hungry, so a tiny kitchen with cookies and cocoa appears.",
 "Congratulations! Jake built a private jet.",
 "Except Grandma started her own airline... and now Jake pays five dollars to ride in the luggage.",
 "What should Jake build next? Tell me in the comments!",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice='am_adam', speed=1.05, lang='en-us')
    # trim silence
    a=np.abs(s); idx=np.where(a>0.01)[0]
    s=s[max(0,idx[0]-200):idx[-1]+800]
    sf.write(f'{D}/vo/l{i:02d}.wav', s, sr)
    out.append({'i':i,'text':l,'dur':len(s)/sr})
    print(i, round(len(s)/sr,2))
json.dump(out, open(f'{D}/vo/lines.json','w'), indent=1)
print('total', sum(o['dur'] for o in out))
