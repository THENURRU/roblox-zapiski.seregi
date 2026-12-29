import os, json, soundfile as sf, numpy as np
D=os.path.dirname(os.path.abspath(__file__))
ROOT=os.path.dirname(D)
from kokoro_onnx import Kokoro
k = Kokoro(f'{ROOT}/kokoro/kokoro-v1.0.onnx',f'{ROOT}/kokoro/voices-v1.0.bin')
lines = [
 "If you bolt helicopter blades onto a riding lawn mower, you can mow the lawn from the sky.",
 "Except the whole mower starts spinning... and Jake spins with it like a top.",
 "So Jake adds a tail rotor. And it lifts off!",
 "But all the cut grass flies straight into Jake's face.",
 "So Jake builds a cockpit with a big glass bubble.",
 "The wind keeps blowing it around, so he adds landing skids and a bigger engine.",
 "Grandma wants to fly too, so Jake adds a second seat in the back.",
 "To find the way home at night, he adds a spotlight and a radar.",
 "And of course: a lemonade holder, a loudspeaker, and a tiny flag.",
 "Congratulations! Jake built a real helicopter.",
 "He flies over the whole neighborhood... and mows every lawn from the sky!",
 "Except he mowed a giant heart into Mr. Miller's lawn... and now Mr. Miller brings Grandma flowers every day.",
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
