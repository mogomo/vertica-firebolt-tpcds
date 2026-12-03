"""narration.py - the spoken text of every take, the master of the clock.

Read from ../narration.md (the spoken words as recorded, one "## NN - Title" section per scene).
One recording per scene: video/AUDIO/voice_<id>.mp3.
"""
import re
from pathlib import Path

_MD = (Path(__file__).resolve().parents[1] / "narration.md").read_text(encoding="utf-8")
TAKES = [(m.group(1), m.group(2).strip(), " ".join(p.strip() for p in m.group(3).strip().split("\n\n")))
         for m in re.finditer(r"^## (\d\d) - (.+?)\n(.*?)(?=^## |\Z)", _MD, re.S | re.M)]

# the scene label at the bottom left during each take
LABELS = {"01": "01 | Firebolt", "02": "02 | Vertica", "03": "03 | The benchmark", "04": "04 | The power run",
          "05": "05 | Query by query", "06": "06 | Why", "07": "07 | Tuned design", "08": "08 | Rewritten queries",
          "09": "09 | The verdict", "10": "10 | Reproduce"}

# the chapters of the video; a music-only chapter card before the first take of each (title only)
CHAPTERS = [("03", "How we tested"), ("04", "Results")]
