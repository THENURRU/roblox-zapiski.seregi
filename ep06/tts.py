import os, json, soundfile as sf, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(D)
from kokoro_onnx import Kokoro
k = Kokoro(f'{ROOT}/kokoro/kokoro-v1.0.onnx',f'{ROOT}/kokoro/voices-v1.0.bin')
lines = [
 "If you put a motor on Grandma's old bathtub, she can take a bath in the middle of the lake.",
 "Except the plug pops out... and the bathtub starts sinking.",
 "So Jake adds two big floats made from old barrels.",
 "But the little motor is so weak... that a family of ducks swims past them.",
 "So Jake drops in a giant boat engine. And it flies!",
 "Now the waves keep splashing Grandma, so Jake adds a windshield.",
 "At night Grandma can't find the dock, so he adds a lighthouse lamp.",
 "Grandma gets cold, so Jake adds a heater and a bubble machine.",
 "And of course: a rubber duck on the front, a towel rack, and a soap holder.",
 "Congratulations! Jake built a real speedboat.",
 "Grandma enters the big boat race and leaves everyone behind!",
 "Except right before the finish, the engine stops... her rubber duck falls off, floats past her... and wins the race.",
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
