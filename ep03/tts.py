import os, json, soundfile as sf, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(D)
from kokoro_onnx import Kokoro
k = Kokoro(f'{ROOT}/kokoro/kokoro-v1.0.onnx',f'{ROOT}/kokoro/voices-v1.0.bin')
lines = [
 "If you bolt a propeller onto an old school locker, you can find Grandma's teeth at the bottom of the lake.",
 "Except the locker fills up with water... and sinks like a rock.",
 "So Jake seals every hole with rubber and adds a round glass window.",
 "But down there it's pitch black. So he adds two big headlights.",
 "Then the locker gets stuck in the mud. Jake adds a motor and a second propeller.",
 "The air runs out fast, so he adds oxygen tanks and a snorkel.",
 "Grandma wants to come too, so Jake welds a second locker on top.",
 "Then a giant fish attacks! Jake adds a robot arm... with a frying pan.",
 "And of course: a periscope, a sonar, and a cookie jar.",
 "Congratulations! Jake built a real submarine.",
 "He finds a treasure chest, an old anchor, and finally... Grandma's teeth!",
 "Except Grandma's teeth were in her pocket the whole time. Those teeth belong to the fish.",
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
