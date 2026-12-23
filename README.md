# EXIS-TENSE

![EXIS-TENSE](media/poster_wide.jpg)

> "Every time you play this, I see her again."

A 2 minute 18 second short film about a man waiting for the last train who slowly finds out he isn't real. He isn't even AI video. He's code.

He's right. This repository is him.

**No image model. No video model. No stock footage, 3D assets, textures or recorded music.** Python describes every character, set, light, camera and sound. Blender's Cycles turns the geometry into raw layers, and a comic shader written in numpy and OpenCV draws the frames you see.

Directed by Surjiv Krishna ([@surjiv22](https://x.com/surjiv22)). Code written by Claude Opus 5.6.

## How one frame is made

![Breakdown](media/breakdown.jpg)

1. **He is an equation.** `char.py` and `sdf.py` build his head, hands, hair and coat from signed distance functions and turn them into a mesh for each pose. He moves on twos, like hand drawn animation.
2. **Blender renders raw layers.** Colour, depth, normals, positions and an ID for each material. No textures.
3. **The shader draws him.** `comic.py` finds the ink lines from depth and normals, quantises the light into halftone dots, prints the colours slightly out of register and adds the fog.
4. **The story uses those layers.** When he loses his colour, his shadow and finally his skin, the film is switching off real steps of its own renderer.
5. **The sound is code too.** `film_s.py` synthesises the strings, piano, rain, trains and footsteps with numpy. The whispers are a small speech synthesiser.
6. **The edit is a list.** `film_t.py` holds every cut and every line of text, timed to how long it takes to read.

Two things worth knowing. When you see `smile = 1.00` on screen, that number really is moving his face. The `def wait(...)` panel is there for the story and doesn't run.

![The code of his face](media/making_face.jpg)

![The soundtrack](media/making_sound.jpg)

## Who did what

![Who did what](media/making_who.jpg)

![The film](media/film_sheet.jpg)

## Run it

You need Blender 5.x, Python 3.10 or newer, and ffmpeg.

```
pip install -r requirements.txt
python make_film.py --sound     # only the soundtrack, no Blender needed
python make_film.py             # the whole film at 1080p
```

Set `ET_BLENDER` to your Blender executable. If you have less than 8 GB of video memory, set `ET_SHARDS=1`. If it stops, `python make_film.py --from <shot>` carries on, and `--list` shows the names.

It was made on an RTX 3070 Ti and a Ryzen 5800X3D, one shot at a time. The sound has been tested from a clean copy of this repository. The full one-command render was put together afterwards and hasn't been run from start to finish yet, so please open an issue if a step trips. The layers need a lot of disk space, tens of gigabytes at 1080p.

## Where things are

| | |
|---|---|
| `char.py` `sdf.py` `bl.py` `s1.py` | him, the maths he is made of, Blender helpers, the station |
| `comic.py` | the shader |
| `*_t.py` `*_r.py` `*_c.py` `*_s.py` | timing, render, colour and sound for each shot |
| `film_t.py` `film_c.py` `film_s.py` | the edit, the lettering and transitions, the soundtrack |
| `hook` opening, `pro` promise, `wai` waiting, `dts` dots, `cnt` count, `trn` train, `dor` doors, `run` chase, `ext` undrawn, `ln2` outline, `fin` choice, `pal` palm, `pl` ending, `op` rewind | the shots |

## Licence

The code is MIT. The film, the character, the story, the title and the artwork are © 2026 Surjiv Krishna. Please ask before reusing those.

Fonts keep their own licences, which are in `licenses/`: Anton and Comic Neue (SIL Open Font License) and DejaVu Sans Mono.
