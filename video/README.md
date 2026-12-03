# The video

*Vertica vs Firebolt: 99 TPC-DS Queries on One Machine, Measured*, about 10 minutes, built with
[manim](https://www.manim.community/) from the narration and the results in this repository.

| File | What |
|---|---|
| `narration.md` | the spoken words, one section per scene (one recording each, `AUDIO/voice_NN.mp3`); `manim/narration.py` reads the takes from it |
| `manim/facts.py` | every number and every trace on screen, read from `../results/` (nothing typed; the temp-files gauge from the runs' host samples): `python facts.py` prints them |
| `manim/scenes/` | one file per scene (`t01_firebolt.py` ... `t10_repo.py`), the opening (`s00_open.py`), the live dashboard (`dash.py`) |
| `manim/film.py`, `timeline.py` | the picture on one timeline; the recorded voice is the clock (each picture cue waits for the words it shows) |
| `manim/words.py`, `audio.py`, `render.sh` | word timings (whisper.cpp), voice levelling, music fit and mix, the parallel render |

The live dashboards (scenes 4, 7 and 8: as delivered, tuned design, tuned design + rewritten queries) replay round 1
of the SF100 runs as recorded in `results/<run>/timings.csv`: every step of a line is a query that ended at that
second of the run, and the amber bands mark Firebolt's long queries while they run. The gauge "temp files on disk"
comes from the 0.5 s host samples kept with each run (the drop of free space on the data disk); they are not part of
this repository, and without them the gauge shows "–". The totals shown after the dashboards are the published ones
(best of 3 rounds, a query that did not finish counted at its 900 s limit).

The music starts with the video at the track's 0:00 and its own ending ends the video; in between, the body of the
track (after its intro, before its ending) is played again in the longest parts that fit (`audio.py music`).

## Render

Needs Python with manim 0.19+ (and Pillow 11.3 on macOS), ffmpeg, whisper.cpp (`whisper-cli` and a model) and a music
track. Paths of this machine go into `manim/local.env` (not in the repository):

```bash
PY=/path/to/python
WHISPER_MODEL=/path/to/ggml-large-v3-turbo.bin
MUSIC_SRC=/path/to/music.wav
```

Put the recordings in `video/AUDIO/voice_01.mp3` ... `voice_10.mp3` (not in the repository), then:

```bash
cd video/manim
python words.py            # when each word is spoken
python audio.py voice      # level the voice
python audio.py music      # fit the music to the timeline
python timeline.py         # print the clock
bash render.sh draft       # 480p15 -> output/draft_Vertica_vs_Firebolt_Measured.mp4
bash render.sh final       # 1080p60 -> output/Vertica_vs_Firebolt_Measured.mp4
```

`ONLY=04 python -m manim -ql film.py Film` renders one scene for a quick look.
