# Making every kind of Short

One guide for all the styles made with this folder. The 3D "In this town" stories have their own rules
(`bounce/STORY_PIPELINE.md`); everything else is here.

## Get ready (once per machine)

```
bash shorts_setup.sh          about a minute: 2D styles, ball videos, the narrator and the listening check
bash shorts_setup.sh --3d     also the 3D stories (Blender as a Python package, about 1 GB more)
```

Then run everything with `.venv/bin/python`. It is for Linux and cloud machines. On Windows or Mac use the `setup` skill.

## Pick a style

| style | start from | look at | drawing time in the cloud |
|---|---|---|---|
| maths and history, bright, with funny people | `tools/starters/maths.py` | `pendulum_video.py`, `archimedes_pi.py`, `newton_leibniz.py` | 1 to 4 min |
| serious academic maths, no people | `tools/starters/serious.py` | `piston_function.py` | about 7 min for 2 min of video |
| 2D horror, "In this town" | `tools/starters/horror.py` | `dont_wave_back.py` | about 3 min |
| PS2 game look, funny or creepy story | `tools/starters/ps2.py` | `invisible_button.py`, `memory_card.py`, `ps2_look.py` | about 2.5 min |
| satisfying ball videos | `tools/ball_videos.py` (plinko, breakout, rings, sphere), `tools/ball_escape.py` | the note at the top of each | about 40 s |
| 3D Roblox-style "In this town" | the `make-town-video` skill | `examples/fish_power`, `examples/drawings_alive` | 1.5 h or more: draw it on a computer with a graphics chip |

## Make a 2D Short

1. Copy the starter to `tools/<name>.py`. Put the words in `SCRIPT`, one sentence per line, with the pause after it.
2. `tools/<name>.py --voice` records the narrator, listens back and prints when each line is said. Look at each line it
   heard differently. Reword it, or spell it the way it sounds in `SAY`.
3. Draw the scenes. Time things to words (`self.since("line", "word")`), never to guessed seconds.
4. `--sheet sheet.jpg` shows one small picture per line and per cut, in a few seconds. Fix what looks wrong and repeat.
   Use `--stills line+1 dir` for a closer look at a few.
5. Draw the video once: `tools/<name>.py out.mp4`. Then `--thumbnail thumb.jpg`.

All the options are in the note at the top of `tools/short_kit.py`. It does the voice, captions, music, sound mix, drawing
on every core, check sheets and thumbnails. Before drawing a person, place or object, look for one that exists:

| from | people | places and things |
|---|---|---|
| `newton_leibniz.py` | `figure` (Newton, Leibniz, helpers; moods, arms, disguises) | apple, tree, quill, `bubble`, `stamp`, `eq`, `frac`, `ess` (S into an integral sign) |
| `archimedes_pi.py` | `person` (Archimedes, soldier) | ship, polygons, map, `box`, `label` |
| `pendulum_video.py` | | pendulums, live matrices, `maths`, `grid`, `arrow` |
| `piston_function.py` | | `Ink` glowing lines, `tex` equations, 3D `surface`, graphs, sound field, star |
| `dont_wave_back.py` | `kid` (Noah, Mia), `tall_man`, `long_hand` | night street, bedroom, front door, hall, clock, `whisper` |
| `invisible_button.py` | `body` + `show`: leo, mum, guard, shoppers | shed, garden, bank, town, game shop, kitchen, bedroom, cars, gamepad |
| `memory_card.py` | `mx` (Max), ellie, ben, bully | park (day, eve, night), school yard, classroom, hall, save point, menus, `dissolve`, `grey` |

New people and places that could be used again belong in the new video's file as plain functions, like these.

## The voice

- "George" (sam's pick, 2026-12-23): a calm British man for every new video on the maths channel, serious or history.
  `audio_tools/george.py`, about 2.4 words a second with the pauses: 60 s is about 145 words. The kit's Maths and Serious
  styles use him. If he gets a name wrong, add its sounds to FIX in that file.
- "Lively man", the narrator of the videos made before that: `audio_tools/lively_man.py`, Kokoro `am_fenrir`, speed 0.83,
  about 2.9 words a second.
- For a shorter video write fewer words. Never change a narrator's speed.
- "Adam" (sam's pick, 2026-12-23): the fast "In this town" voice for every new story on the meme channel, 3D, PS2, horror
  or cartoon. `audio_tools/adam.py`, about 4 words a second: 60 s is about 240 words, less the silences. It is the default
  in `make_voice.py` and in the kit's PS2 and Horror styles; in `voices.json` write `"voice": "adam"`.
- One voice for everyone in a story.
- A second voice, a deep man, was chosen for one 3D story: `audio_tools/cast_voices.py`, `"voice": "supertonic:6"`.
  Its licence (OpenRAIL-M) asks you to say the voice is computer made, so put "AI voice" in the description.
- Kokoro is Apache 2.0, so it is fine for a channel that earns money. Check the licence before using any other voice, music
  or sound. The music here is made in code; `assets/sfx` is covered by `assets/sfx/LICENSES.md`.

## What makes them good

- Something is on screen and moving in the very first frame, and the first sentence is the hook.
- The picture shows what the line says, at the moment it is said. A new picture every 2 to 4 seconds.
- Captions sit at about three quarters of the way down. Keep drawings above them, and nothing important near the edges.
- Calculate maths instead of typing in numbers. Check history, and write the sources at the top of the file.
- Horror: silence before a scare, one quiet scare, and a last line that changes how the first shot looks.
- PS2: no logos, sounds, button signs or designs from real games.

## 3D stories on a computer with a graphics chip

The cloud needs 4 to 9 seconds a frame; a laptop needed about 1 second. Do the script, voice, plan and
`make_video.py check` in the cloud, draw the beats on the computer (`"gpu_backend": "opengl"` in settings.json if frames come
out black, one `bounce/run.py` per beat with `SEG=i`, two at once, plugged in), then finish in the cloud with
`story_render.py <clip> --only-post`. Copy frame 2 of each beat over frame 1 first, because frame 1 has the wrong faces, and
look through every beat for broken frames.
