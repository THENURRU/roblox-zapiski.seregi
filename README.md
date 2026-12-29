# roblox-zapiski.seregi — Jake Builds

English, Roblox-style animated Shorts in the "how to turn X into Y" build format
(adapted from the Instagram account @zapiski.seregi). Channel: **Jake Builds**.

## Episodes

| Folder | Episode |
| --- | --- |
| `ep01/` | Grandma's rocking chair → private jet (68 s) |
| `ep02/` | Grandma's shopping cart → monster truck (63 s) |
| `ep03/` | Old school locker → submarine (64 s) |
| `ep04/` | Grandma's wheelchair → race car (68 s) |
| `ep05/` | Doghouse → tank (68 s) |
| `ep06/` | Grandma's bathtub → speedboat (63 s) |
| `ep07/` | Lawn mower → helicopter (65 s, native 1080×1920 render) |

Each episode folder has:

| File | What it is |
| --- | --- |
| `scene.html` | three.js scene: blocky characters, blueprint "snap" parts, shots, word-by-word captions, `renderAt(t)` |
| `tts.py` | Kokoro TTS voiceover (voice `am_adam`, speed 1.05) → `vo/*.wav` + `vo/lines.json` |
| `timeline.json` | shot start/length, built from the voiceover line lengths |
| `audio.py` | synthesized music + SFX cues, ducked under the voice → `mix_raw.wav` |

Shared tools in the root (pick the episode with `EP=ep02`, default `ep01`):

| File | What it is |
| --- | --- |
| `render.js` | renders a frame range to mp4 (`EP=ep02 node render.js START END out.mp4`) |
| `shot.js` | renders test stills to `test/` (`EP=ep02 node shot.js 1 5.5 10`) |
| `brand.js` | renders `out/avatar.png` and `out/banner.png` (uses `ep01/scene.html`) |
| `out/CHANNEL_KIT.md` | channel name, description, upload settings, next episode ideas |

## Rebuild an episode

```bash
npm install                      # three.js
pip install kokoro-onnx soundfile numpy pillow
mkdir -p kokoro && cd kokoro
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
cd ..
EP=ep02
python3 $EP/tts.py               # voiceover (then rebuild timeline.json if lines changed)
python3 $EP/audio.py && ffmpeg -i $EP/mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 $EP/mix.wav
python3 -m http.server 8790 &    # serve the repo root
N=$(python3 -c "import json,math;print(math.ceil(json.load(open('$EP/timeline.json'))['total']*30))")
Q=$(( (N+3)/4 ))
for i in 0 1 2 3; do EP=$EP node render.js $((i*Q)) $(( (i+1)*Q < N ? (i+1)*Q : N )) $EP/part$i.mp4 & done; wait
printf "file part%s.mp4\n" 0 1 2 3 > $EP/list.txt
ffmpeg -f concat -safe 0 -i $EP/list.txt -i $EP/mix.wav -vf scale=1080:1920:flags=lanczos \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest $EP/final.mp4
```

Not affiliated with Roblox Corporation. All characters, music and sound effects are original.
