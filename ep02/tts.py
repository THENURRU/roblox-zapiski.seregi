import os, json, soundfile as sf, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(D)
from kokoro_onnx import Kokoro
k = Kokoro(f'{ROOT}/kokoro/kokoro-v1.0.onnx',f'{ROOT}/kokoro/voices-v1.0.bin')
lines = [
 "If you bolt tractor tires onto Grandma's shopping cart, she never waits in line again.",
 "Except the cart has no engine... so Jake has to push it. Uphill.",
 "So he bolts on a lawn mower engine. And it goes!",
 "But the cart can't turn... and smashes right into the watermelons.",
 "So Jake adds a steering wheel and a big comfy seat.",
 "Now the cart is way too tall for Grandma. So Jake builds her a tiny elevator.",
 "The groceries keep flying out, so the basket gets a roof, doors and windows.",
 "Then Grandma wants more power. Jake drops in a giant V8 engine.",
 "To survive the bumps, he adds four monster shocks.",
 "And of course: headlights, a horn, and a cup holder for Grandma's tea.",
 "Congratulations! Jake built a monster truck.",
 "Except Grandma entered the monster truck show, crushed every car and won the trophy... and guess who has to wash it.",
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
