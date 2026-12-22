# roblox-zapiski.seregi — Jake Builds

English, Roblox-style animated Shorts in the "how to turn X into Y" build format
(adapted from the Instagram account @zapiski.seregi). Channel: **Jake Builds**.

## Episode 1: Grandma's rocking chair → private jet (68 s, 9:16)

| File | What it is |
| --- | --- |
| `scene.html` | three.js scene: blocky characters, blueprint "snap" parts, 14 shots, word-by-word captions, `renderAt(t)` and `renderBrand(kind)` |
| `tts.py` | Kokoro TTS voiceover (voice `am_adam`, speed 1.05) → `vo/*.wav` + `vo/lines.json` |
| `timeline.json` | shot start/length, built from the voiceover line lengths |
| `audio.py` | synthesized music + SFX, ducked under the voice → `mix_raw.wav` |
| `render.js` | renders a frame range to mp4 with Playwright (`node render.js START END out.mp4`) |
| `shot.js` | renders test stills to `test/` (`node shot.js 1 5.5 10`) |
| `brand.js` | renders `out/avatar.png` and `out/banner.png` |
| `out/CHANNEL_KIT.md` | channel name, description, upload settings, next episode ideas |

## Rebuild

```bash
npm install                      # three.js
pip install kokoro-onnx soundfile numpy pillow
mkdir -p kokoro && cd kokoro
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
cd ..
python3 tts.py                   # voiceover
python3 audio.py && ffmpeg -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 mix.wav
python3 -m http.server 8790 &    # scene.html is loaded from this server
# 2049 frames at 30 fps, split into 4 parallel parts
for i in 0 1 2 3; do node render.js $((i*513)) $(((i+1)*513)) part$i.mp4 & done; wait
printf "file part%s.mp4\n" 0 1 2 3 > list.txt
ffmpeg -f concat -safe 0 -i list.txt -i mix.wav -vf scale=1080:1920:flags=lanczos \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest Jake_Rocking_Chair_Jet.mp4
```

Not affiliated with Roblox Corporation. All characters, music and sound effects are original.
