import os, json, soundfile as sf, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(D)
from kokoro_onnx import Kokoro
k = Kokoro(f'{ROOT}/kokoro/kokoro-v1.0.onnx',f'{ROOT}/kokoro/voices-v1.0.bin')
lines = [
 "If you strap a leaf blower to Grandma's wheelchair, she gets to bingo before everyone else.",
 "Except the leaf blower is way too strong... and Grandma flies straight into the bushes.",
 "So Jake adds a seat belt and a racing helmet.",
 "But the little wheels wobble like crazy. So he bolts on four racing tires.",
 "Grandma keeps knocking down mailboxes, so Jake adds a steering wheel and brakes.",
 "Now it's too slow for Grandma. Jake drops in a jet engine from the junkyard.",
 "At top speed the car starts to take off, so he adds a giant spoiler.",
 "Then it starts raining, so Jake builds a bubble roof with tiny wipers.",
 "And of course: racing stripes, a lucky number seven, and a knitting basket.",
 "Congratulations! Jake built a real race car.",
 "Grandma enters the big race, passes every single car, and takes first place!",
 "Except the prize was a lifetime supply of prunes... and Grandma gave all of them to Jake.",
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
