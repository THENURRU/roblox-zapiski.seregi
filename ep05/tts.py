import os, json, soundfile as sf, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(D)
from kokoro_onnx import Kokoro
k = Kokoro(f'{ROOT}/kokoro/kokoro-v1.0.onnx',f'{ROOT}/kokoro/voices-v1.0.bin')
lines = [
 "If you bolt tank tracks onto a doghouse, Biscuit can finally catch the mailman.",
 "Except the doghouse is way too heavy... and Biscuit can't move it even one inch.",
 "So Jake adds an old scooter engine. And it moves!",
 "But Biscuit can't see where he's going... and drives right through Grandma's flowers.",
 "So Jake cuts a hatch in the roof and adds a periscope.",
 "The mailman runs way too fast, so Jake adds a turbo with two giant exhausts.",
 "Then the neighbor's cat starts throwing water balloons. So Jake adds armor made of frying pans.",
 "Biscuit wants to fire back, so Jake builds a turret... that shoots tennis balls.",
 "And of course: a doggy steering wheel, a bone holder, and a tiny flag.",
 "Congratulations! Jake built a real tank.",
 "Biscuit chases the mailman across the whole town... and finally catches him!",
 "Except the mailman just had a package for Biscuit... and now Biscuit drives Jake to school every day.",
 "What should Jake build next? Tell me in the comments!",
]
out=[]
for i,l in enumerate(lines):
    s,sr = k.create(l, voice='am_adam', speed=1.05, lang='en-us')
    a=np.abs(s); idx=np.where(a>0.01)[0]
    s=s[max(0,idx[0]-200):idx[-1]+800]
    sf.write(f'{D}/vo/l{i:02d}.wav', s, sr)
    out.append({'i':i,'text':l,'dur':len(s)/sr})
    print(i, round(len(s)/sr,2))
json.dump(out, open(f'{D}/vo/lines.json','w'), indent=1)
print('total', sum(o['dur'] for o in out))
