# Sage and Sum TikTok engine (built 12 Dec 2026)
Deterministic HTML/CSS/canvas animation filmed frame-by-frame with Playwright, plus a fully synthesized
(original, commercially safe) soundtrack and SFX in numpy.

Setup in a fresh container:
  npm init -y && npm i @fontsource/anton @fontsource/inter @fontsource/jetbrains-mono
Make a video:
  1. python3 cfg.py            -> config.json (all timings, shared by picture and sound)
  2. node render.js penny.html stills 1.8,13.3,23.2   (check key frames first)
  3. render in 4 parallel chunks: node render.js penny.html video s1.mp4 0 6.5  (etc.)
  4. ffmpeg concat (list.txt) -> joined.mp4 ; python3 audio.py -> audio.wav
  5. mux + loudnorm I=-14. Keep a 1080p master; for Chrome upload make a 720p two-pass copy under 2 MB.
penny.html is the first episode ("1 cent doubled vs 1 million"): copy it as a starting point for new concepts,
but change the visual style each time (layout, palette use, transitions, metaphor).
