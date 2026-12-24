# A Breathtaking Pace

A two-minute film, with sound, about how fast people have come this far.

On 12 September 1962, John F. Kennedy stood in a stadium in Texas and squeezed fifty thousand years of history into fifty, so that a year on his clock is a thousand of ours. The film takes him at his word. His voice sets the clock, and as the years get shorter, the cuts get faster.

The pictures and voices are real: 401 photographs, paintings, drawings and objects, clips from 14 films, Kennedy, and NASA's own launch call. Nobody in it was generated. The rest is drawn, and the music played, by the code in `src/`.

The finished film is attached to the [latest release](../../releases/latest): `a-breathtaking-pace.mp4` is the best copy (269 MB) and `a-breathtaking-pace-small.mp4` is easier to send (92 MB). Both are 1920 × 1080, 30 pictures a second. Watch it in the dark, full screen, loud.

**It flashes hard and fast, on purpose, and is not safe for people with photosensitive epilepsy.** In 16 of its 120 seconds it goes past the broadcast safety limit (more than three flashes a second over a quarter of the picture): 0:04 to 0:05, 0:15 to 0:24, 0:39 to 0:40, 1:17 to 1:18 and 1:50 to 1:54. At its worst, near 1:52, the whole picture flashes. Put a warning in front of it if you show it to others. The numbers come from `tools/flashes.py`, which is a measurement and not a certified test.

![Every half second of the film, in order](docs/overview.jpg)

## What happens

| Time | |
| --- | --- |
| 0:00 | Flint on steel, a flame, a hand on a cave wall. A red pencil draws a ring around it, and the ring starts to turn. |
| 0:14 | **First drop.** One unbroken fall through 72 circles people made or found, from a spiral cut in stone to an eclipse made by two spacecraft flying in line. |
| 0:24 | Kennedy's clock. Caves, writing, printing, steam, light, flight, penicillin, the atom, each closer to midnight than the last. |
| 0:53 | Midnight. Everything stops, and an eye looks back. |
| 0:54 | **Second drop.** Everything people stood on end, everything they flew, every light they lit, everything they wrote. The machines tap out one word in Morse code: HUMAN. |
| 1:18 | A giant rocket, new metals, new colours, and a count from four. |
| 1:31 | **Last drop.** Sixty years of launches burn in one spot. Then faces with their eyes held in one place, then hands, then footprints, then the whole film again in under five seconds. |
| 1:54 | Silence. Darkness. One more spark. |

The red pencil is the thread. It is the ring, then the hand of the clock, the axis of every tower, the horizon under every wing, the ring around the light, the Morse code, the ruler beside the rocket, and the ring again.

## What is true

- **The speech** is Kennedy's address at Rice University ([recording](https://commons.wikimedia.org/wiki/File:President_Kennedys_Speech_at_Rice_University.wav), [text](https://en.wikisource.org/wiki/We_choose_to_go_to_the_moon)). It is cut. Whole phrases are left out, pauses are shorter, and it plays 6.5% faster than he spoke (the last two lines 2% faster). He said "if America's new spacecraft succeeds in reaching Venus, we will have literally reached the stars"; the film leaves out the part about Venus and shows "…" there. The last line, "man, in his quest for knowledge and progress, is determined and cannot be deterred", comes from earlier in the speech.
- **"Fifty thousand years of recorded history"** is his way of putting it. Writing is a little over five thousand years old.
- **The countdown and "humanity's next great voyage begins"** are NASA's call for Artemis II on 1 April 2026. Each phrase was moved onto the beat, by less than a tenth of a second, and one sentence is left out: "The crew of Artemis II now bound for the Moon." The engines and the crowd were recorded that day too.
- **The year under a picture** is when the thing in it was made, launched or first done, not when a modern photograph of it was taken. Old dates are rounded. Where the picture's own record gives no year, the film shows none.
- **363 feet** is the height of the Saturn V. Kennedy only promised "more than 300".
- **Three pictures were drawn by computers** before this film was: the Mandelbrot set, a map of the internet in 2005, and a globe of Venus made from radar. No picture in the film is an artist's impression, going by its own record (`tools/real.py`).
- **The Moon on the television** is from *A Trip to the Moon* (1902), placed inside a set from the early 1950s.
- **The faces** are real portraits and photographs. They were cropped, tinted and turned so that the eyes line up, and nothing in them was redrawn.

Drawn by code: the red pencil, the painted starry wall and the rays behind the cut-out towers and aircraft, the sparks and firelight, the lettering, the grain and the dust.

## Showing it to others

[CREDITS.md](CREDITS.md) lists where every picture, film and sound came from. 116 of the pictures ask to be credited, and 72 of those are share-alike. So if you publish the film, publish that list with it, and offer the film under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

## Checked in the finished file

| Check | Result |
| --- | --- |
| Length | 120.000 seconds, 3,600 pictures |
| Words heard by a listening program, against the words on screen | 156 of 159 (98.1%); the three are "the" for "a", "telephone" for "telephones", and how "50,000" is written |
| Drum hits with a picture change within one frame | first drop 24 of 24, second 55 of 56, last 66 of 70 |
| Sound against picture | no drift at 15, 40, 60 and 95 seconds |
| Loudness | −12.1 LUFS, highest peak −0.1 dB, no clipping |
| Silence | nothing at all from 1:53.6 to 1:55.9, and from 1:59 to the end |
| Frozen or damaged parts | none |

## The files

| File | What it does |
| --- | --- |
| `src/timeline.py` | the one clock that picture and sound both follow, and every spoken line |
| `src/film.py` | the first drop, and the command that draws the film |
| `src/act_a.py`, `src/act_b.py`, `src/act_c.py` | the opening and the clock; towers, wings, light and code; the rocket, the last drop and the silence |
| `src/circles.py` | the 72 circles |
| `src/engine.py`, `src/kit.py` | the picture engine: light, colour, motion blur, film grain, the pencil, the captions |
| `src/synth.py`, `src/music.py` | every instrument and the score, made from scratch |
| `src/voice.py`, `src/call.py` | cut Kennedy and NASA to the beat |
| `src/make.sh` | draws the film in five parts at once and joins them |
| `tools/` | fetching and cutting out pictures, writing the credits, and the checks |
| `lists/` | what each picture is, where it is fetched from, and where its eyes, tips and edges are |
| `cloud/` | rents one graphics card machine on Google Cloud, and gives it back |

## Making it again

It needs Linux, an NVIDIA graphics card (an L4 draws the whole film in two minutes, and packing it takes four more), FFmpeg, the EB Garamond typeface (`fonts-ebgaramond`), and Python 3.12 with `torch`, `numpy`, `scipy`, `pillow` and `soundfile`.

The pictures, film clips and voices the film uses are in `material.tar` (970 MB), which is too big for GitHub. It sits next to this file on the computer the film was made on. Unpack it into `~/f`, copy `src/` and `tools/` there as well, and run these from `~/f`. Unpack it on Linux: Windows confuses two of the picture names.

```
python3 tools/clips.py unpack clips_small clips
python3 src/music.py audio out/music.wav
bash src/make.sh out/film.mp4 24
python3 tools/check_film.py out/film.mp4 30
python3 tools/flashes.py out/film.mp4
python3 tools/soundcheck.py out/film.mp4
```

After changing which pictures are used, write the credits again:

```
python tools/credits.py src lists/pictures_meta.json .
python tools/links.py pictures.json
```

To rent a machine, make a key with `ssh-keygen -t ed25519 -f cloud/key -N ""`, set `GCP_PROJECT` to a Google Cloud project, and run `python cloud/rent.py hunt 30`. It deletes itself after ten hours. `python cloud/rent.py delete` does it sooner.
