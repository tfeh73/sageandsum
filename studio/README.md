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

Episode 4 (15 Dec 2026): coffee.html + coffee_cfg.py + vo_coffee.py + audio_coffee.py, "How tall is your coffee habit?".
All-canvas storybook world, one continuous log zoom-out along a tower of cups (stops in coffee_cfg.py), cup character,
cut-a-bill scene, 260 vs 1 split. Order: coffee_cfg.py, vo_coffee.py (writes vo/N.wav), audio_coffee.py (audio.wav), render.js.

Episode 5 (16 Dec 2026): game.html + game_cfg.py + vo_game.py + audio_game.py, "Your salary is a video game". Pixel-art side-scroller
(world drawn at 135x240, scaled x8; Press Start 2P font: npm i @fontsource/press-start-2p), wallet hero with a 2,500 HP bar, game over on day 24,
retry with savings first and a daily limit. Chiptune soundtrack in code. Order: vo_game.py, game_cfg.py, audio_game.py, render.js.

Episode 6 (17 Dec 2026): bath.html + bath_cfg.py + vo_bath.py + audio_bath.py, "1 bottle a day did this". Retro pink bathroom cutaway: 365 water
bottles fill a bath, rubber duck character, empties pile up, overflow, tap costs EUR 0.50, refill. Opens on the flooded result, then rewinds to day 1.
Order: vo_bath.py, bath_cfg.py, audio_bath.py, render.js. Voice bm_george, lang en-gb. 1080p two-pass at 900k is about 3.6 MB and uploads fine.

Episode 7 (18 Dec 2026): snow.html + snow_cfg.py + vo_snow.py + audio_snow.py, "It started with EUR 1". Papercut winter night: a penguin runs on a
snowball that grows with the 52-week savings challenge (EUR 1,378) and sweeps up a snowman, then 52 pine trees are the bar chart and flip into a ski slope.
Opens on the result, rewinds, and loops by growing the cold open out of the ball. Order: vo_snow.py, snow_cfg.py, audio_snow.py, render.js (2 chunks, about 2 min on 2 cores).

Episode 8 (19 Dec 2026): knit.html + knit_cfg.py + vo_knit.py + audio_knit.py, "Christmas ends in 2029". The whole picture is knitted: a 108x216 canvas is
mapped to V-shaped stitches (MAP + shade texture), with crisp Anton text under the stitch shading and sewn-on labels on top. The EUR 800 debt is a reindeer's
jumper: payments unravel it, interest knits it back (macro scene: 1 stitch = EUR 1). Scene changes are re-knit row by row with needles.
Order: vo_knit.py, knit_cfg.py, audio_knit.py, render.js (2 chunks).

Episode 9 (20 Dec 2026): tower.html + tower_cfg.py + vo_tower.py + audio_tower.py, "Rent ate 5 months". A calendar apartment block (12 floors, 365 windows, one
per day of pay) drawn on canvas; five monsters with stretchy arms slap their colour on the windows they take, seasons change in the sky, a EUR 50 bill gets
kicked off the roof, fireworks, and rent is back on 1 January (loops into the hook). Order: vo_tower.py, tower_cfg.py, audio_tower.py, render.js (2 chunks).
