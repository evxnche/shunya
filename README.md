# shunya

A one-minute film about what India made, told as a countdown on its own digits: ९ ८ ७ ६ ५ ४ ३ २ १ ०. Same look as [meghdoot](https://github.com/evxnche/meghdoot) ("monsoon terminal"), without its letter-built weather.

- `shunya.mp4`: the film. 60 s, 1920 × 1080, 30 fps, with sound. The master is 151,266,136 bytes, SHA-256 `bccbc937c199949448254dde5dabd411de7e816979034b3f417d85efde371e3a`.
- `shunya-35mb.mp4`: the same film at the same size and frame rate, compressed harder.
- Both films are too big for git, so they are only on EZ, in this folder, and on this project's GitHub releases page. A new render of `shunya.mp4` replaces the one here.
- `CREDITS.md`: every artwork, and where each fact comes from.

## How it is built

- One clock: 128 beats at 128 bpm is exactly 60 seconds. Every scene is a multiple of eight beats, except the flight (10) and the title (12, then 2 of dark).
- Scene *n* shows *n* things: nine floors, eight pieces, seven instruments, six seasons, five animals, four bricks, three palm leaves, two syllables, one unbroken shot, and nothing.
- The zero carved in Gwalior stays on screen: it becomes the countdown display, then the moon, then the last thing you see.
- The bass plays the pattern light, heavy, heavy all the way through. Scene 2 tells you what it was: 0 1 1.

## Set up on a new computer

Needs Node 20.11 or newer, ffmpeg, and Chrome or Chromium. The scripts are bash, so on Windows run them in Git Bash.

```
cd node && npm ci && cd ..
tools/film.sh        makes the sound if it is missing, draws every scene, writes shunya.mp4
```

The browser is found in this order: `CHROMIUM=path`, `/usr/bin/chromium`, then the installed Google Chrome (`CHANNEL=msedge` for Edge). `WORKERS=4` sets how many browsers draw at once. The paper grain is random, so a new render looks the same but is not byte-identical; the sound is.

The two Python checks need `numpy scipy soundfile pyloudnorm pillow`, in a `.venv` here. The folders `originals/` (downloaded museum scans, cut-out work), `parts/`, `.venv/` and `node/node_modules/` were left out because they are large; none is needed to rebuild the film. Links to every scan are in `CREDITS.md`.

## Make it again

```
tools/film.sh                 draw every scene, then join with the sound
tools/film.sh six flight      draw only these scenes again
node tools/render.mjs --at 18,22.8 folder      stills, in beats

cat tools/_head.js tools/score.js tools/_tail.js > tools/sound.mjs && node tools/sound.mjs originals/sound.wav

.venv/bin/python tools/check.py shunya.mp4            cuts, black and frozen stretches, flashing
.venv/bin/python tools/hear.py shunya.mp4 hear.png    loudness, holes, hits on the beat
```

Scenes are in `src/scenes.js`, shared drawing in `src/kit.js`, scene order in `src/film.js`, the music in `tools/score.js`.
